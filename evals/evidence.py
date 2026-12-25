import argparse
import json
import time
from pathlib import Path

from app.tools.search import web_search
from app.agents.grounded_researcher import _allowed

TOPICS = Path("evals/topics.json")
RAW = Path("outputs/benchmark_raw.jsonl")
OUT = Path("outputs/evidence.json")

def queries(topic):
    return [f"{topic} official report", f"{topic} statistics 2025",
            f"{topic} study findings", f"{topic} data analysis"]

def collect(topic, per_query=5, cap=16):
    seen, out = set(), []
    for q in queries(topic):
        for h in web_search(q, max_results=per_query):
            if h["url"] and h["snippet"] and h["url"] not in seen and _allowed(h["url"]):
                seen.add(h["url"])
                out.append(h)
        time.sleep(1)
    return out[:cap]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()

    topics = json.loads(TOPICS.read_text(encoding="utf-8"))
    ev = {}
    if OUT.exists() and not args.refresh:
        ev = json.loads(OUT.read_text(encoding="utf-8"))

    grounded = {}
    for line in RAW.read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            if r["variant"] == "grounded":
                bucket = grounded.setdefault(r["topic_id"], {})
                for s in r.get("sources", []):
                    bucket[s["url"]] = s

    OUT.parent.mkdir(exist_ok=True)
    for t in topics:
        entry = ev.get(t["id"], {})
        if len(entry.get("independent", [])) < 3:
            print(f"[evidence] {t['id']} {t['topic']}")
            entry["independent"] = collect(t["topic"])
        entry["grounded"] = list(grounded.get(t["id"], {}).values())
        ev[t["id"]] = entry
        OUT.write_text(json.dumps(ev, ensure_ascii=False, indent=2), encoding="utf-8")

    thin = [k for k, v in ev.items() if len(v["independent"]) < 3]
    print("Topics with fewer than 3 independent snippets:", thin or "none")

if __name__ == "__main__":
    main()