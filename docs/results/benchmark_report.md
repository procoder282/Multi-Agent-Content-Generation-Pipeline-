# Benchmark report

Quality = mean of hook, clarity, tone (1-5, blind LLM judge). Unverified claims = specific statistics or named-source attributions per post (counted, not fact-checked). Values are mean ± SD.

| Variant | n | Quality | Hook | Clarity | Tone | Unverified claims | Compliant | Tokens | Latency (s) | Review rounds |
|---|---|---|---|---|---|---|---|---|---|---|
| baseline | 3 | 3.44 ± 0.39 | 2.67 ± 0.58 | 4.00 ± 0.00 | 3.67 ± 0.58 | 1.00 ± 1.00 | 0% | 433.33 ± 84.65 | 1.12 ± 0.26 | 0.00 ± 0.00 |
| linear | 3 | 3.78 ± 0.19 | 3.67 ± 0.58 | 3.67 ± 0.58 | 4.00 ± 0.00 | 8.00 ± 2.00 | 100% | 8534.33 ± 1305.67 | 14.68 ± 2.66 | 0.00 ± 0.00 |
| feedback | 3 | 3.89 ± 0.38 | 3.33 ± 0.58 | 4.33 ± 0.58 | 4.00 ± 0.00 | 6.33 ± 2.52 | 100% | 11461.67 ± 3669.93 | 17.53 ± 4.51 | 1.67 ± 0.58 |

## Cost-effectiveness vs baseline

| Variant | Quality gain | Extra tokens | Gain per +1,000 tokens |
|---|---|---|---|
| linear | +0.33 | 8,101 | 0.041 |
| feedback | +0.44 | 11,028 | 0.040 |

## Feedback loop behaviour

- Approved: 100% of runs
- Loop triggered (more than 1 review round): 67% of runs

## Latency noise check

- Runs with any retry/backoff: 6 of 9
- Total backoff time: 263s (excluded from the latency column)