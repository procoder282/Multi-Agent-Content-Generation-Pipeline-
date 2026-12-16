import json, sys
from pathlib import Path
from app.graphs.baseline import run_baseline
from app.graphs.linear import build_linear_graph
from app.graphs.feedback import build_feedback_graph

def summarize(metrics):
    return {
        "calls": len(metrics),
        "total_tokens": sum(m["total_tokens"] for m in metrics),
        "total_latency_s": round(sum(m["latency_s"] for m in metrics), 2),
    }

if __name__ == "__main__":
    topic = sys.argv[1] if len(sys.argv) > 1 else "Why ICPC teaches you more than LeetCode"

    base = run_baseline(topic)
    linear = build_linear_graph().invoke({"topic": topic, "metrics": []})
    fb = build_feedback_graph().invoke({"topic": topic, "metrics": [], "revision_count": 0})

    print("\n=== FEEDBACK PIPELINE ===\n", fb["final_post"])
    print("\nApproved:", fb["approved"], "| Review rounds:", fb["revision_count"])
    print("Last issues:", fb["issues"])

    result = {
        "topic": topic,
        "baseline": summarize(base["metrics"]),
        "linear": summarize(linear["metrics"]),
        "feedback": {**summarize(fb["metrics"]),
                     "rounds": fb["revision_count"], "approved": fb["approved"]},
    }
    print("\n", json.dumps(result, indent=2))
    Path("outputs").mkdir(exist_ok=True)
    Path("outputs/last_run.json").write_text(json.dumps(result, indent=2))