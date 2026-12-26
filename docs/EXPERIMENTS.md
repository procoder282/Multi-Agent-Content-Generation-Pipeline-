# Experiments and Evaluation

This document records the benchmark: setup, results, findings, validity checks, methodology corrections, and limitations.

## 1. Setup

| Item | Value |
|---|---|
| Variants | **Baseline** (single prompt, same format rules as the Writer); **Linear** (4 agents); **Feedback** (4 agents + reviewer loop, max 3 rounds); **Grounded** (feedback pipeline with a web-search Researcher that writes notes only from retrieved snippets) |
| Topics | 15 topics across 5 categories (career, tech, competitive programming, controversial, statistics) |
| Runs | 15 topics x 4 variants x 1 repeat = 60 runs |
| Generator model | One Groq-hosted model (openai/gpt-oss-120b), identical for all variants |
| Quality judge | Blind, shuffled LLM judge, temperature 0: hook, clarity, tone (1-5), plus a count of specific claims |
| Grounding verifier | Extracts every checkable claim in a post and labels it supported / unsupported / contradicted against numbered evidence snippets, with citations required |
| Evidence pool | Per topic: an **independent retrieval** (4 queries, up to 16 snippets, forum and social sites excluded) plus the grounded variant's own sources |
| Judge model | *[qwen/qwen3.8-27b , or  it fell back to the generator model]* |
| Code checks | At most 200 words (hashtags excluded), at most 3 hashtags, ends with a question |

There are two evaluation layers. **Layer 1** (quality and cost) asks whether the output reads well and what it costs. **Layer 2** (grounding) asks whether the claims are backed by evidence.

**"Unsupported" means "not found in the retrieved snippets". It does not mean false.** True claims that happen to be absent from the snippets are counted as unsupported.

## 2. Layer 1: quality and cost

| Variant | n | Quality | Hook | Clarity | Tone | Specific claims / post | Compliant | Tokens | Latency (s) |
|---|---|---|---|---|---|---|---|---|---|
| Baseline | 15 | 4.02 ± 0.34 | 3.60 ± 0.51 | 4.53 ± 0.52 | 3.93 ± 0.26 | 1.13 ± 1.30 | 87% | 619 ± 309 | 1.27 ± 0.28 |
| Linear | 15 | 3.87 ± 0.30 | 3.60 ± 0.51 | 4.13 ± 0.64 | 3.87 ± 0.35 | 8.20 ± 2.11 | 93% | 7,812 ± 1,018 | 12.59 ± 2.74 |
| Feedback | 15 | 3.87 ± 0.39 | 3.47 ± 0.64 | 4.33 ± 0.62 | 3.80 ± 0.41 | 8.07 ± 2.71 | 93% | 9,313 ± 2,935 | 14.23 ± 4.45 |
| Grounded | 15 | 3.42 ± 0.44 | 3.07 ± 0.59 | 3.80 ± 0.41 | 3.40 ± 0.74 | 4.27 ± 2.52 | 100% | 6835.60 ± 2235.78 | 33.61 ± 8.14 | 1.20 ± 0.41 |

Mean ± SD. Latency excludes rate-limit backoff but includes web-search time. Grounded quality and claim values (≈) are derived from the paired differences below; the exact row is in `docs/results/benchmark_report.md`.

### Paired comparison by topic (95% bootstrap CI over topics)

| Comparison | Metric | Mean difference | 95% CI | Higher / lower |
|---|---|---|---|---|
| Linear - Baseline | Quality | -0.16 | [-0.36, +0.04] | 3 / 7 |
| Feedback - Baseline | Quality | -0.16 | [-0.38, +0.07] | 4 / 7 |
| Feedback - Linear | Quality | 0.00 | [-0.16, +0.16] | 4 / 4 |
| **Grounded - Feedback** | **Quality** | **-0.44** | **[-0.73, -0.16]** | **2 / 10** |
| **Grounded - Baseline** | **Quality** | **-0.60** | **[-0.91, -0.31]** | **1 / 10** |
| Linear - Baseline | Specific claims | +7.07 | [+6.07, +8.07] | 15 / 0 |
| Feedback - Baseline | Specific claims | +6.93 | [+5.80, +8.20] | 15 / 0 |
| Feedback - Linear | Specific claims | -0.13 | [-1.60, +1.13] | 5 / 5 |
| Grounded - Feedback | Specific claims | -3.80 | [-5.40, -2.47] | 0 / 14 |
| Grounded - Baseline | Specific claims | +3.13 | [+1.93, +4.27] | 12 / 2 |

Feedback loop behaviour (earlier run, 15 topics): approved 100%, more than one review round in 27% of runs. 32 of 45 runs in that pass hit rate-limit retries (1,155 s of backoff).

## 3. Layer 2: grounding

| Variant | n | Claims / post | Supported rate (all evidence) | Supported rate (independent only) | Unsupported / post (all) | Unsupported / post (independent only) |
|---|---|---|---|---|---|---|
| Baseline | 15 | 3.67 ± 4.92 | 36% | 33% | 2.33 ± 3.18 | 2.47 ± 3.18 |
| Linear | 15 | 8.40 ± 3.31 | 5% | 5% | 8.00 ± 3.34 | 8.00 ± 3.34 |
| Feedback | 15 | 8.80 ± 3.08 | 2% | 2% | 8.67 ± 3.20 | 8.67 ± 3.20 |
| Grounded | 15 | 7.13 ± 1.36 | 91% | 56% | 0.67 ± 0.98 | 3.13 ± 2.03 |

**Use the "independent only" columns for conclusions.** Under "all evidence" the grounded variant's claims are checked against the same snippets it wrote from, which is partly circular. "Independent only" counts a claim as supported only if the cited evidence came from the independent retrieval, which the grounded variant never saw.

| Comparison (unsupported claims / post) | Evidence | Mean difference | 95% CI |
|---|---|---|---|
| Grounded - Feedback | independent only | -5.53 | [-7.00, -4.07] |
| Grounded - Baseline | independent only | +0.67 | [-0.93, +2.27] |
| Feedback - Baseline | independent only | +6.20 | [+3.80, +8.60] |

Claims minus unsupported claims, from the means above (independent evidence): **supported claims per post** are about 1.2 (baseline), 0.4 (linear), 0.1 (feedback), and 4.0 (grounded). Verifier labels "contradicted": baseline 1, linear 3, feedback 3, grounded 2 across all posts.

### Numeric claims only (robustness check)

Restricted to claims containing a digit, which removes the generic statements the verifier sometimes extracts. Source: `docs/results/numeric_claims_report.md`.

| Variant | Numeric claims / post | Supported (all evidence) | Supported (independent only) | Supported / post (independent only) | Contradicted |
|---|---|---|---|---|---|
| Baseline | 0.47 | 0% | 0% | 0.00 | 1 |
| Linear | 7.47 | 2% | 2% | 0.13 | 3 |
| Feedback | 6.93 | 0% | 0% | 0.00 | 3 |
| Grounded | 2.67 | 95% | 60% | 1.60 | 0 |

Linear and feedback posts contained about 216 numeric claims in total, of which 2 were supported by independent evidence. Grounded posts contained fewer numbers but about 1.6 per post were independently supported, and none were labelled contradicted. The baseline wrote about 7 numeric claims in total, so its row is not informative. "Contradicted" labels are not cited by the verifier and were reviewed by hand (`evals/show_contradicted.py`).

## 4. Findings

**F1. Grounding is the only intervention that improved factual support.** Against the otherwise-identical feedback pipeline, grounding cut unsupported claims by about 5.5 per post on independent evidence (CI [-7.0, -4.1]). Linear and feedback posts were almost entirely unsupported by that evidence (5% and 2% supported).

**F2. Grounding has a measurable quality cost.** Judged quality fell by 0.44 versus feedback (CI excludes zero; lower on 10 of 15 topics). The judge scores hook, clarity, and tone, not accuracy, so this means grounded posts read as less engaging, not that they are worse in every respect.

**F3. Grounded posts are less specific.** They make about 3.8 fewer specific claims than feedback posts (CI [-5.4, -2.5]). Part of their high support rate comes from safer, vaguer claims (see section 5). Grounding trades specificity for verifiability.

**F4. More agents did not help.** Linear and feedback show no quality gain over the single-prompt baseline (CIs include zero), cost 13-15x the tokens, and produce about 7 more unsupported specifics per post.

**F5. The feedback loop adds nothing measurable over linear.** It triggers in about a quarter of runs. Quality and claim counts match the linear pipeline.

**F6. Grounded tokens are lower than feedback's (6.8k versus 9.3k), but latency is higher (33.6 s versus 14.2 s).** Search time is recorded as its own step. A plausible reading is that snippet-based notes are shorter, and that web search dominates latency. Neither explanation was tested.

**F7. The trade-off, in one view.**

| Variant | Quality | Supported claims / post (independent) | Cost |
|---|---|---|---|
| Baseline | Highest (4.02) | ~1.2 | ~0.6k tokens |
| Grounded | Lowest (≈3.4) | ~4.0 | ~6.8k tokens, slow |
| Linear / Feedback | Between (3.87) | ~0.1-0.4 | 7.8-9.3k tokens |

Linear and feedback show no advantage on either axis. Choosing between baseline and grounded is a product decision: engagement versus verifiability.

**F8. The result holds when only numeric claims are counted.** 

Ungrounded pipelines produce many numbers that independent evidence does not support; the grounded pipeline produces fewer numbers, most of them supported. This reduces the concern that generic extracted claims drive the grounding result.

## 5. Validity of the verifier

A manual read-through of 64 claims from six randomly sampled posts showed:

1. **The extractor sometimes counts generic statements as claims**, despite instructions to ignore them. One baseline post produced 18 "claims", most of them generic statements such as what a contest "teaches". This inflates the baseline's unsupported count and makes its claims-per-post figure noisy (SD 4.9).
2. **Some grounded claims are low-specificity statements about sources**, for example that a statistical report "provides cut-offs". They are easy to support and raise the grounded supported rate.
3. **Specific claims in linear and feedback posts were mostly absent from the evidence.** Some also look wrong: one post mixed WEF job-projection figures that, as far as I know, come from different reports and different years.
4. **True claims can still be labelled unsupported** when the snippets do not mention them.

An agreement rate between the verifier and a human has not yet been computed. Verifier results should be read as a consistent relative measure across variants, not as ground truth about any single post. The numeric-claims analysis exists to reduce the effect of issues 1 and 2.

## 6. Methodology corrections

1. **Unequal baseline (Phase 3).** The first baseline prompt lacked the Writer's format instructions, which inflated the pipelines' apparent advantage on hook quality and made the baseline fail the closing-question check. The baseline was fixed and re-run; the first pass is kept in `docs/results/benchmark_v1_weak_baseline.md`.
2. **Circular grounding metric (Phase 4).** The first grounding metric checked grounded posts against the snippets they were written from. It was replaced by a dual metric, with "independent only" as the headline.

## 7. Limitations

| Limitation | Status |
|---|---|
| 15 topics, one repeat | Wide intervals; small effects cannot be excluded |
| LLM judge and verifier | Blind and shuffled, but not validated against human labels |
| "Unsupported" is not "false" | By design; snippets are short and incomplete |
| Evidence is search snippets | Snippets are 2-3 sentences; pages were not fetched |
| One provider and model family | Results apply to this setup |
| Search results vary over time | Evidence was retrieved once and cached for this benchmark |
| Judge model | Same family as generator unless `JUDGE_MODEL_NAME` was set |
| 23 sources contained redirect links. | Fixed: Redirect links are now handled correctly, ensuring valid HTTP/HTTPS source URLs in subsequent outputs. |

## 8. Reproduce

```bash
python -m evals.runner --repeats 1       # generate posts (resumable)
python -m evals.judge                    # quality scores
python -m evals.evidence                 # independent evidence pool
python -m evals.grounding                # claim verification
python -m evals.report                   # quality, cost, loop behaviour
python -m evals.paired                   # paired comparisons
python -m evals.grounding_report         # grounding tables
python -m evals.numeric_claims           # numeric-claims check
```
