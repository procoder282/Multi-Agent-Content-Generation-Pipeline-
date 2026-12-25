import json
import statistics as st
from collections import defaultdict
from pathlib import Path

JUDGED = Path("outputs/benchmark_judged.jsonl")
REPORT = Path("docs/results/benchmark_report.md")
VARIANTS = ["baseline", "linear", "feedback", "grounded"]

def ms(vals):
    if not vals:
        return "n/a"
    sd = st.stdev(vals) if len(vals) > 1 else 0.0
    return f"{st.mean(vals):.2f} ± {sd:.2f}"

def main():
    by = defaultdict(list)
    for l in JUDGED.read_text(encoding="utf-8").splitlines():
        if l.strip():
            r = json.loads(l)
            by[r["variant"]].append(r)

    out = ["# Benchmark report", "",
           "Quality = mean of hook, clarity, tone (1-5, blind LLM judge). "
           "Unverified claims = specific statistics or named-source attributions per post "
           "(counted, not fact-checked). Values are mean ± SD.", "",
           "| Variant | n | Quality | Hook | Clarity | Tone | Unverified claims | Compliant | Tokens | Latency (s) | Review rounds |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    stats = {}
    for v in VARIANTS:
        rs = by.get(v, [])
        if not rs:
            continue
        q = [r["quality"] for r in rs]
        tok = [r["summary"]["total_tokens"] for r in rs]
        stats[v] = (st.mean(q), st.mean(tok))
        out.append(
            f"| {v} | {len(rs)} | {ms(q)} | {ms([r['scores']['hook'] for r in rs])} "
            f"| {ms([r['scores']['clarity'] for r in rs])} | {ms([r['scores']['tone'] for r in rs])} "
            f"| {ms([r['unverified_claims'] for r in rs])} "
            f"| {100 * st.mean([r['compliance']['compliant'] for r in rs]):.0f}% "
            f"| {ms(tok)} | {ms([r['summary']['total_latency_s'] for r in rs])} "
            f"| {ms([r['rounds'] for r in rs])} |")

    out += ["", "## Cost-effectiveness vs baseline", "",
            "| Variant | Quality gain | Extra tokens | Gain per +1,000 tokens |", "|---|---|---|---|"]
    if "baseline" in stats:
        bq, bt = stats["baseline"]
        for v in ("linear", "feedback", "grounded"):
            if v in stats:
                dq, dt = stats[v][0] - bq, stats[v][1] - bt
                per = f"{dq / (dt / 1000):.3f}" if dt > 0 else "n/a"
                out.append(f"| {v} | {dq:+.2f} | {dt:,.0f} | {per} |")

    fb = by.get("feedback", [])
    if fb:
        out += ["", "## Feedback loop behaviour", "",
                f"- Approved: {100 * st.mean([bool(r['approved']) for r in fb]):.0f}% of runs",
                f"- Loop triggered (more than 1 review round): {100 * st.mean([r['rounds'] > 1 for r in fb]):.0f}% of runs"]

    allrs = [r for v in VARIANTS for r in by.get(v, [])]
    if allrs:
        waits = [r["summary"]["retry_wait_s"] for r in allrs]
        out += ["", "## Latency noise check", "",
                f"- Runs with any retry/backoff: {sum(w > 0 for w in waits)} of {len(waits)}",
                f"- Total backoff time: {sum(waits):.0f}s (excluded from the latency column)"]

    text = "\n".join(out)
    print(text)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(text, encoding="utf-8")

if __name__ == "__main__":
    main()