"""Robustness check: restrict the grounding analysis to claims that contain a number.

The verifier sometimes extracts generic statements as 'claims'. Numeric claims
(statistics, counts, dates) are the least ambiguous, so this isolates them.
Uses only already-saved verifier output; makes no API calls.
"""
import json
import re
from collections import defaultdict
from pathlib import Path

J = Path("outputs/grounding_judged.jsonl")
OUT = Path("docs/results/numeric_claims_report.md")
VARIANTS = ["baseline", "linear", "feedback", "grounded"]

def has_number(text):
    return bool(re.search(r"\d", text))

def main():
    rows = [json.loads(l) for l in J.read_text(encoding="utf-8").splitlines() if l.strip()]
    agg = defaultdict(lambda: {"posts": 0, "claims": 0, "sup_all": 0, "sup_ind": 0, "contra": 0})
    contradicted = []
    for r in rows:
        a = agg[r["variant"]]
        a["posts"] += 1
        for c in r["claims"]:
            if not has_number(c["claim"]):
                continue
            a["claims"] += 1
            if c["label"] == "supported":
                a["sup_all"] += 1
                if any(e.startswith("I") for e in c["evidence"]):
                    a["sup_ind"] += 1
            if c["label"] == "contradicted":
                a["contra"] += 1
                contradicted.append(f"- {r['variant']} {r['topic_id']}: {c['claim']}")

    out = ["# Numeric-claims robustness check", "",
           "Only claims containing a digit (statistics, counts, dates). Includes some "
           "incidental numbers (for example 'five megatrends'). Supported means found in the "
           "retrieved snippets; it does not mean true.", "",
           "| Variant | Posts | Numeric claims / post | Supported (all evidence) | Supported (independent only) | Supported / post (independent only) | Contradicted |",
           "|---|---|---|---|---|---|---|"]
    for v in VARIANTS:
        a = agg.get(v)
        if not a or not a["posts"]:
            continue
        n = a["claims"]
        pct = lambda x: f"{100 * x / n:.0f}%" if n else "n/a"
        out.append(f"| {v} | {a['posts']} | {n / a['posts']:.2f} | {pct(a['sup_all'])} "
                   f"| {pct(a['sup_ind'])} | {a['sup_ind'] / a['posts']:.2f} | {a['contra']} |")
    out += ["", "## Claims labelled contradicted (review by hand)", ""] + (contradicted or ["None."])
    text = "\n".join(out)
    print(text)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(text, encoding="utf-8")

if __name__ == "__main__":
    main()