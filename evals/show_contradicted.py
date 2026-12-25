import json
import re
from pathlib import Path

evid = json.loads(Path("outputs/evidence.json").read_text(encoding="utf-8"))

def snippets(entry):
    ind = entry.get("independent", [])
    urls = {s["url"] for s in ind}
    gro = [s for s in entry.get("grounded", []) if s["url"] not in urls]
    return ind + gro

for line in Path("outputs/grounding_judged.jsonl").read_text(encoding="utf-8").splitlines():
    if not line.strip():
        continue
    r = json.loads(line)
    for c in r["claims"]:
        if c["label"] != "contradicted":
            continue
        print(f"\n[{r['variant']} {r['topic_id']}] {c['claim']}")
        terms = re.findall(r"[A-Z][A-Za-z]{2,}|\d[\d.,]*", c["claim"])
        shown = 0
        for s in snippets(evid.get(r["topic_id"], {})):
            text = s["title"] + " " + s["snippet"]
            if any(t in text for t in terms) and shown < 3:
                print(f"  - {s['url']}\n    {s['snippet'][:300]}")
                shown += 1
        if shown == 0:
            print("  (no snippet mentions the claim's key terms)")