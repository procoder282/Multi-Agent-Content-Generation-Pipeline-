import json
import os
import random
import re
import statistics as st
from pathlib import Path

from app.agents.base import call_llm

RAW = Path("outputs/benchmark_raw.jsonl")
JUDGED = Path("outputs/benchmark_judged.jsonl")
JUDGE_MODEL = os.getenv("JUDGE_MODEL_NAME") or None   # None -> falls back to MODEL_NAME

SYSTEM = (
    "You are a strict LinkedIn content evaluator. You will see a topic and a post. "
    "Score each dimension from 1 to 5 (1 = poor, 3 = acceptable, 5 = excellent). "
    "Use the full range and do not be generous.\n"
    "- hook: does the first line make a busy reader stop scrolling?\n"
    "- clarity: is it easy to follow, well structured, free of fluff?\n"
    "- tone: does it sound like a credible, natural LinkedIn professional post?\n"
    "Also count unverified_claims: the number of specific statistics, percentages, "
    "currency amounts, counts, or attributions to named reports, surveys or organizations "
    "in the post. Do NOT try to verify them; just count them.\n"
    'Reply with ONLY JSON: {"hook": int, "clarity": int, "tone": int, "unverified_claims": int}'
)

def parse(text):
    text = re.sub(r"```(?:json)?", "", text)
    m = re.search(r"\{.*\}", text, re.DOTALL)
    try:
        d = json.loads(m.group(0))
        out = {k: int(d[k]) for k in ("hook", "clarity", "tone", "unverified_claims")}
        if not all(1 <= out[k] <= 5 for k in ("hook", "clarity", "tone")):
            return None
        return out
    except Exception:
        return None

def compliance(post):
    body = re.sub(r"#\w+", "", post).strip()
    words = len(body.split())
    tags = len(re.findall(r"#\w+", post))
    c = {"words": words, "hashtags": tags,
         "within_200_words": words <= 200,
         "within_3_hashtags": tags <= 3,
         "ends_with_question": body.endswith("?")}
    c["compliant"] = c["within_200_words"] and c["within_3_hashtags"] and c["ends_with_question"]
    return c

def main():
    raw = [json.loads(l) for l in RAW.read_text(encoding="utf-8").splitlines() if l.strip()]
    done = set()
    if JUDGED.exists():
        for l in JUDGED.read_text(encoding="utf-8").splitlines():
            if l.strip():
                r = json.loads(l)
                done.add((r["topic_id"], r["repeat"], r["variant"]))

    todo = [r for r in raw if (r["topic_id"], r["repeat"], r["variant"]) not in done]
    random.shuffle(todo)                      # blind + shuffled order
    print(f"{len(todo)} posts to judge")

    for r in todo:
        user = f"Topic: {r['topic']}\n\nPost:\n{r['post']}"
        try:
            text, _ = call_llm("judge", SYSTEM, user, temperature=0.0, model=JUDGE_MODEL)
        except Exception as err:
            print(f"[fail] judge call: {err}")
            continue
        s = parse(text)
        if s is None:
            print(f"[warn] unparseable judge output for {r['topic_id']} {r['variant']}")
            continue
        rec = {**r,
               "scores": {k: s[k] for k in ("hook", "clarity", "tone")},
               "quality": round(st.mean([s["hook"], s["clarity"], s["tone"]]), 3),
               "unverified_claims": s["unverified_claims"],
               "compliance": compliance(r["post"])}
        with JUDGED.open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

if __name__ == "__main__":
    main()