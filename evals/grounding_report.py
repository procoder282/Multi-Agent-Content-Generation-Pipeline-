import json
import random
import statistics as st
from collections import defaultdict
from pathlib import Path

J = Path("outputs/grounding_judged.jsonl")
REPORT = Path("docs/results/grounding_report.md")
VARIANTS = ["baseline", "linear", "feedback", "grounded"]

def ms(vals):
    sd = st.stdev(vals) if len(vals) > 1 else 0.0
    return f"{st.mean(vals):.2f} ± {sd:.2f}"

def rate(rs, key):
    total = sum(r["n_claims"] for r in rs)
    return f"{100 * sum(r[key] for r in rs) / total:.0f}%" if total else "n/a"

def paired(by_key, metric, a, b):
    d = [m[a][metric] - m[b][metric] for m in by_key.values() if a in m and b in m]
    random.seed(0)
    boots = sorted(st.mean(random.choices(d, k=len(d))) for _ in range(5000))
    return len(d), st.mean(d), boots[125], boots[4874]

def main():
    rows = [json.loads(l) for l in J.read_text(encoding="utf-8").splitlines() if l.strip()]
    by_var, by_key = defaultdict(list), defaultdict(dict)
    for r in rows:
        by_var[r["variant"]].append(r)
        by_key[(r["topic_id"], r["repeat"])][r["variant"]] = r

    out = ["# Grounding report", "",
           "Every post is checked claim by claim against one shared evidence set per topic. "
           "**Unsupported means not found in the retrieved snippets, not false.** "
           "'Independent only' counts a claim as supported only if cited evidence comes from "
           "the independent retrieval, which removes any advantage the grounded variant gets "
           "from its own sources being in the pool. Rates are totals across posts. "
           "Per-post values are mean ± SD.", "",
           "| Variant | n | Claims / post | Supported rate (all evidence) | Supported rate (independent only) | Unsupported / post (all) | Unsupported / post (independent only) |",
           "|---|---|---|---|---|---|---|"]
    for v in VARIANTS:
        rs = by_var.get(v, [])
        if rs:
            out.append(f"| {v} | {len(rs)} | {ms([r['n_claims'] for r in rs])} "
                       f"| {rate(rs, 'supported_union')} | {rate(rs, 'supported_independent')} "
                       f"| {ms([r['unsupported_union'] for r in rs])} "
                       f"| {ms([r['unsupported_independent'] for r in rs])} |")

    out += ["", "## Paired comparison by topic (unsupported claims per post)", "",
            "| Comparison | Evidence | Mean difference | 95% CI | Topics |",
            "|---|---|---|---|---|"]
    for a, b in [("grounded", "feedback"), ("grounded", "baseline"), ("feedback", "baseline")]:
        for metric, label in [("unsupported_union", "all"), ("unsupported_independent", "independent only")]:
            if all(any(a in m for m in by_key.values()) for _ in (0,)) and by_var.get(a) and by_var.get(b):
                n, mean, lo, hi = paired(by_key, metric, a, b)
                out.append(f"| {a} - {b} | {label} | {mean:+.2f} | [{lo:+.2f}, {hi:+.2f}] | {n} |")

    g = by_var.get("grounded", [])
    if g:
        no_src = sum(r["grounded_sources"] == 0 for r in g)
        out += ["", f"Grounded runs with zero retrieved sources (fell back to qualitative notes): {no_src} of {len(g)}."]

    text = "\n".join(out)
    print(text)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(text, encoding="utf-8")

if __name__ == "__main__":
    main()