import json, sys
from pathlib import Path
from app.graphs.baseline import run_baseline
from app.graphs.linear import build_linear_graph
from app.graphs.feedback import build_feedback_graph
from app.graphs.grounded import build_grounded_graph

def summarize(metrics):
    return {
        "llm_calls": len([m for m in metrics if m["agent"] != "search"]),
        "total_tokens": sum(m["total_tokens"] for m in metrics),
        "total_latency_s": round(sum(m["latency_s"] for m in metrics), 2),
    }

if __name__ == "__main__":
    topic = sys.argv[1] if len(sys.argv) > 1 else "Why ICPC teaches you more than LeetCode"
    init = {"topic": topic, "metrics": [], "revision_count": 0}

    results = {
        "baseline": run_baseline(topic),
        "linear": build_linear_graph().invoke(dict(init)),
        "feedback": build_feedback_graph().invoke(dict(init)),
        "grounded": build_grounded_graph().invoke(dict(init)),
    }
    for name, res in results.items():
        print(f"\n=== {name.upper()} ===\n{res['final_post']}")
    print("\nSOURCES (grounded):")
    for s in results["grounded"].get("sources", []):
        print(" -", s["url"])

    summary = {name: summarize(r["metrics"]) for name, r in results.items()}
    print("\n", json.dumps(summary, indent=2))
    Path("outputs").mkdir(exist_ok=True)
    Path("outputs/last_run.json").write_text(json.dumps(summary, indent=2))