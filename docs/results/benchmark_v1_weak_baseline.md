# Benchmark report

Quality = mean of hook, clarity, tone (1-5, blind LLM judge). Unverified claims = specific statistics or named-source attributions per post (counted, not fact-checked). Values are mean ± SD.

| Variant | n | Quality | Hook | Clarity | Tone | Unverified claims | Compliant | Tokens | Latency (s) | Review rounds |
|---|---|---|---|---|---|---|---|---|---|---|
| baseline | 14 | 3.71 ± 0.29 | 3.00 ± 0.39 | 4.21 ± 0.43 | 3.93 ± 0.27 | 1.57 ± 1.83 | 0% | 436.79 ± 39.67 | 1.23 ± 0.19 | 0.00 ± 0.00 |
| linear | 13 | 3.87 ± 0.26 | 3.62 ± 0.51 | 4.08 ± 0.64 | 3.92 ± 0.28 | 8.08 ± 2.22 | 92% | 7883.00 ± 1079.74 | 13.27 ± 2.25 | 0.00 ± 0.00 |
| feedback | 13 | 3.85 ± 0.40 | 3.38 ± 0.65 | 4.31 ± 0.63 | 3.85 ± 0.38 | 7.69 ± 2.66 | 92% | 9490.77 ± 3092.99 | 15.00 ± 4.26 | 1.31 ± 0.48 |

## Cost-effectiveness vs baseline

| Variant | Quality gain | Extra tokens | Gain per +1,000 tokens |
|---|---|---|---|
| linear | +0.16 | 7,446 | 0.021 |
| feedback | +0.13 | 9,054 | 0.015 |

## Feedback loop behaviour

- Approved: 100% of runs
- Loop triggered (more than 1 review round): 31% of runs

## Latency noise check

- Runs with any retry/backoff: 28 of 40
- Total backoff time: 1031s (excluded from the latency column)