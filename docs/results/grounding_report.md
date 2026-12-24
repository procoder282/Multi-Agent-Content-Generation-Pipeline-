# Grounding report

Every post is checked claim by claim against one shared evidence set per topic. **Unsupported means not found in the retrieved snippets, not false.** 'Independent only' counts a claim as supported only if cited evidence comes from the independent retrieval, which removes any advantage the grounded variant gets from its own sources being in the pool. Rates are totals across posts. Per-post values are mean ± SD.

| Variant | n | Claims / post | Supported rate (all evidence) | Supported rate (independent only) | Unsupported / post (all) | Unsupported / post (independent only) |
|---|---|---|---|---|---|---|
| baseline | 15 | 3.67 ± 4.92 | 36% | 33% | 2.33 ± 3.18 | 2.47 ± 3.18 |
| linear | 15 | 8.40 ± 3.31 | 5% | 5% | 8.00 ± 3.34 | 8.00 ± 3.34 |
| feedback | 15 | 8.80 ± 3.08 | 2% | 2% | 8.67 ± 3.20 | 8.67 ± 3.20 |
| grounded | 15 | 7.13 ± 1.36 | 91% | 56% | 0.67 ± 0.98 | 3.13 ± 2.03 |

## Paired comparison by topic (unsupported claims per post)

| Comparison | Evidence | Mean difference | 95% CI | Topics |
|---|---|---|---|---|
| grounded - feedback | all | -8.00 | [-9.73, -6.47] | 15 |
| grounded - feedback | independent only | -5.53 | [-7.00, -4.07] | 15 |
| grounded - baseline | all | -1.67 | [-3.40, -0.20] | 15 |
| grounded - baseline | independent only | +0.67 | [-0.93, +2.27] | 15 |
| feedback - baseline | all | +6.33 | [+3.87, +8.73] | 15 |
| feedback - baseline | independent only | +6.20 | [+3.80, +8.60] | 15 |

Grounded runs with zero retrieved sources (fell back to qualitative notes): 0 of 15.