import json
import os
import random
import re
from pathlib import Path
from urllib.parse import urlparse

from app.agents.base import call_llm

RAW = Path("outputs/benchmark_raw.jsonl")
EVID = Path("outputs/evidence.json")
OUT = Path("outputs/grounding_judged.jsonl")
JUDGE_MODEL = os.getenv("JUDGE_MODEL_NAME") or None

SYSTEM = (
    "You are a strict fact-verification judge. You receive a LinkedIn post and numbered "
    "evidence snippets (ids like I1, I2, G1). Extract every specific, checkable factual "
    "claim in the post: statistics, dates, counts, named reports or surveys, and concrete "
    "factual assertions. Ignore opinions, rhetorical questions, and generic statements.\n"
    "For each claim give a label:\n"
    "- supported: the evidence explicitly states it (numbers must match; paraphrase is fine)\n"
    "- unsupported: the evidence does not state it\n"
    "- contradicted: the evidence states something different\n"
    "Use ONLY the evidence, never your own knowledge. For supported claims, list the "
    "evidence ids that state it.\n"
    'Reply with ONLY JSON: {"claims": [{"claim": "...", "label": "supported|unsupported|'
    'contradicted", "evidence": ["I1"]}]}. If there are no specific claims, return {"claims": []}.'
)

def build_evidence(entry):
    ind = entry.get("independent", [])
    ind_urls = {s["url"] for s in ind}
    gro = [s for s in entry.get("grounded", []) if s["url"] not in ind_urls]
    items, ids = [], set()
    for prefix, group in (("I", ind), ("G", gro)):
        for i, s in enumerate(group, 1):
            eid = f"{prefix}{i}"
            ids.add(eid)
            items.append(f"[{eid}] {s['title']} ({urlparse(s['url']).netloc})\n{s['snippet']}")
    return "\n\n".join(items), ids

def parse(text, valid_ids):
    text = re.sub(r"```(?:json)?", "", text)
    m = re.search(r"\{.*\}", text, re.DOTALL)
    try:
        out = []
        for c in json.loads(m.group(0))["claims"]:
            label = str(c["label"]).lower()
            if label not in ("supported", "unsupported", "contradicted"):
                return None
            ids = [e for e in c.get("evidence", []) if e in valid_ids]
            if label == "supported" and not ids:
                label = "unsupported"      # no valid citation -> not supported
            out.append({"claim": str(c["claim"]), "label": label, "evidence": ids})
        return out
    except Exception:
        return None

def main():
    raw = [json.loads(l) for l in RAW.read_text(encoding="utf-8").splitlines() if l.strip()]
    evid = json.loads(EVID.read_text(encoding="utf-8"))
    done = set()
    if OUT.exists():
        for l in OUT.read_text(encoding="utf-8").splitlines():
            if l.strip():
                r = json.loads(l)
                done.add((r["topic_id"], r["repeat"], r["variant"]))

    todo = [r for r in raw if (r["topic_id"], r["repeat"], r["variant"]) not in done]
    random.shuffle(todo)
    print(f"{len(todo)} posts to verify")

    for r in todo:
        text_ev, ids = build_evidence(evid.get(r["topic_id"], {}))
        if not ids:
            print(f"[warn] no evidence for {r['topic_id']}; skipped")
            continue
        user = f"Post:\n{r['post']}\n\nEvidence:\n{text_ev}"
        try:
            reply, _ = call_llm("verifier", SYSTEM, user, temperature=0.0, model=JUDGE_MODEL)
        except Exception as err:
            print(f"[fail] verifier call: {err}")
            continue
        claims = parse(reply, ids)
        if claims is None:
            print(f"[warn] unparseable verifier output for {r['topic_id']} {r['variant']}")
            continue
        n = len(claims)
        sup_union = sum(c["label"] == "supported" for c in claims)
        sup_ind = sum(c["label"] == "supported" and any(e.startswith("I") for e in c["evidence"])
                      for c in claims)
        rec = {
            "topic_id": r["topic_id"], "repeat": r["repeat"], "variant": r["variant"],
            "n_claims": n,
            "supported_union": sup_union, "supported_independent": sup_ind,
            "unsupported_union": n - sup_union, "unsupported_independent": n - sup_ind,
            "contradicted": sum(c["label"] == "contradicted" for c in claims),
            "grounded_sources": len(r.get("sources", [])),
            "claims": claims,
        }
        with OUT.open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

if __name__ == "__main__":
    main()