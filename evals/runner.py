import argparse
import json
import random
import time
from pathlib import Path

from app.graphs.baseline import run_baseline
from app.graphs.linear import build_linear_graph
from app.graphs.feedback import build_feedback_graph
from app.graphs.grounded import build_grounded_graph

TOPICS = Path("evals/topics.json")
RAW = Path("outputs/benchmark_raw.jsonl")
VARIANTS = ["baseline", "linear", "feedback", "grounded"]

def summarize(metrics):
    return {
        "calls": len([m for m in metrics if m["agent"] != "search"]),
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

def run_variant(variant, topic, graphs):
    if variant == "baseline":
        return run_baseline(topic)
    if variant == "linear":
        return graphs["linear"].invoke({"topic": topic, "metrics": []})
    return graphs[variant].invoke({"topic": topic, "metrics": [], "revision_count": 0})

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repeats", type=int, default=1)
    ap.add_argument("--limit", type=int, default=None, help="use first N topics")
    ap.add_argument("--pause", type=float, default=2.0, help="seconds between runs")
    ap.add_argument("--only", type=str, default=None, help="run a single variant")
    args = ap.parse_args()

    topics = json.loads(TOPICS.read_text(encoding="utf-8"))[: args.limit]
    RAW.parent.mkdir(exist_ok=True)
    done = load_done()
    graphs = {"linear": build_linear_graph(), "feedback": build_feedback_graph(),
              "grounded": build_grounded_graph()}
    variants = [args.only] if args.only else VARIANTS

    for rep in range(1, args.repeats + 1):
        for t in topics:
            order = variants[:]
            random.shuffle(order)
            for variant in order:
                key = (t["id"], rep, variant)
                if key in done:
                    continue
                print(f"[run] {t['id']} rep{rep} {variant}")
                try:
                    res = run_variant(variant, t["topic"], graphs)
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
                    "sources": res.get("sources", []),
                }
                with RAW.open("a", encoding="utf-8") as f:
                    f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                time.sleep(args.pause)

if __name__ == "__main__":
    main()