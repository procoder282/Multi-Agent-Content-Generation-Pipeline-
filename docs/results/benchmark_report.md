# Benchmark report

Quality = mean of hook, clarity, tone (1-5, blind LLM judge). Unverified claims = specific statistics or named-source attributions per post (counted, not fact-checked). Values are mean ± SD.

| Variant | n | Quality | Hook | Clarity | Tone | Unverified claims | Compliant | Tokens | Latency (s) | Review rounds |
|---|---|---|---|---|---|---|---|---|---|---|
| baseline | 15 | 4.02 ± 0.34 | 3.60 ± 0.51 | 4.53 ± 0.52 | 3.93 ± 0.26 | 1.13 ± 1.30 | 87% | 618.53 ± 308.91 | 1.27 ± 0.28 | 0.00 ± 0.00 |
| linear | 15 | 3.87 ± 0.30 | 3.60 ± 0.51 | 4.13 ± 0.64 | 3.87 ± 0.35 | 8.20 ± 2.11 | 93% | 7811.80 ± 1017.81 | 12.59 ± 2.74 | 0.00 ± 0.00 |
| feedback | 15 | 3.87 ± 0.39 | 3.47 ± 0.64 | 4.33 ± 0.62 | 3.80 ± 0.41 | 8.07 ± 2.71 | 93% | 9313.00 ± 2934.74 | 14.23 ± 4.45 | 1.27 ± 0.46 |
| grounded | 15 | 3.42 ± 0.44 | 3.07 ± 0.59 | 3.80 ± 0.41 | 3.40 ± 0.74 | 4.27 ± 2.52 | 100% | 6835.60 ± 2235.78 | 33.61 ± 8.14 | 1.20 ± 0.41 |

## Cost-effectiveness vs baseline

| Variant | Quality gain | Extra tokens | Gain per +1,000 tokens |
|---|---|---|---|
| linear | -0.16 | 7,193 | -0.022 |
| feedback | -0.16 | 8,694 | -0.018 |
| grounded | -0.60 | 6,217 | -0.096 |

## Feedback loop behaviour

- Approved: 100% of runs
- Loop triggered (more than 1 review round): 27% of runs

## Latency noise check

- Runs with any retry/backoff: 39 of 60
- Total backoff time: 1309s (excluded from the latency column)