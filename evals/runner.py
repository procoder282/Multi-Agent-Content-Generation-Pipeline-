import argparse
import json
import random
import time
from pathlib import Path

from app.graphs.baseline import run_baseline
from app.graphs.linear import build_linear_graph
from app.graphs.feedback import build_feedback_graph

TOPICS = Path("evals/topics.json")
RAW = Path("outputs/benchmark_raw.jsonl")
VARIANTS = ["baseline", "linear", "feedback"]

def summarize(metrics):
    return {
        "calls": len(metrics),
        "total_tokens": sum(m["total_tokens"] for m in metrics),
        "total_latency_s": round(sum(m["latency_s"] for m in metrics), 2),
        "retries": sum(m.get("retries", 0) for m in metrics),
        "retry_wait_s": round(sum(m.get("retry_wait_s", 0) for m in metrics), 2),
    }

def load_done():
    done = set()
    if RAW.exists():
        for line in RAW.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                done.add((r["topic_id"], r["repeat"], r["variant"]))
    return done

def run_variant(variant, topic, linear_g, feedback_g):
    if variant == "baseline":
        return run_baseline(topic)
    if variant == "linear":
        return linear_g.invoke({"topic": topic, "metrics": []})
    return feedback_g.invoke({"topic": topic, "metrics": [], "revision_count": 0})

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repeats", type=int, default=1)
    ap.add_argument("--limit", type=int, default=None, help="use first N topics")
    ap.add_argument("--pause", type=float, default=2.0, help="seconds between runs")
    args = ap.parse_args()

    topics = json.loads(TOPICS.read_text(encoding="utf-8"))[: args.limit]
    RAW.parent.mkdir(exist_ok=True)
    done = load_done()
    linear_g, feedback_g = build_linear_graph(), build_feedback_graph()

    for rep in range(1, args.repeats + 1):      # repeats outermost: partial runs stay balanced
        for t in topics:
            order = VARIANTS[:]
            random.shuffle(order)               # interleave variants to spread rate-limit noise
            for variant in order:
                key = (t["id"], rep, variant)
                if key in done:
                    continue
                print(f"[run] {t['id']} rep{rep} {variant}")
                try:
                    res = run_variant(variant, t["topic"], linear_g, feedback_g)
                except Exception as err:
                    print(f"[fail] {key}: {err}")
                    continue
                rec = {
                    "topic_id": t["id"], "category": t["category"], "topic": t["topic"],
                    "repeat": rep, "variant": variant,
                    "post": res["final_post"],
                    "summary": summarize(res["metrics"]),
                    "metrics": res["metrics"],
                    "rounds": res.get("revision_count", 0),
                    "approved": res.get("approved"),
                    "issues": res.get("issues", []),
                }
                with RAW.open("a", encoding="utf-8") as f:
                    f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                time.sleep(args.pause)

if __name__ == "__main__":
    main()