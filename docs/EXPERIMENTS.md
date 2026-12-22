# Experiments and Evaluation

This document records the Phase 3 benchmark: setup, results, findings, a methodology correction, and limitations.

## 1. Setup

| Item | Value |
|---|---|
| Variants | Baseline (single prompt), Linear (4 agents), Feedback (4 agents + reviewer loop, max 3 rounds) |
| Topics | 15 topics across 5 categories (career, tech, competitive programming, controversial, statistics) |
| Runs | 15 topics x 3 variants x 1 repeat = 45 runs |
| Generator model | Single Groq-hosted model set via `MODEL_NAME`, identical for all variants |
| Judge | Blind LLM judge, temperature 0, posts shuffled; scores hook, clarity, tone (1-5) and counts specific statistics or named-source attributions |
| Judge model | *[the `qwen/qwen3.8-27b` used, or note that it fell back to the generator model]* |
| Code checks | At most 200 words (hashtags excluded), at most 3 hashtags, ends with a question |
| Execution | Variant order shuffled per topic; rate-limit retries recorded separately from latency |

Quality is the mean of hook, clarity, and tone. "Unverified claims" is a **count of specific claims** per post. It is not a measure of whether they are true.

## 2. Results

| Variant | n | Quality | Hook | Clarity | Tone | Unverified claims | Compliant | Tokens | Latency (s) | Review rounds |
|---|---|---|---|---|---|---|---|---|---|---|
| Baseline | 15 | 4.02 ± 0.34 | 3.60 ± 0.51 | 4.53 ± 0.52 | 3.93 ± 0.26 | 1.13 ± 1.30 | 87% | 619 ± 309 | 1.27 ± 0.28 | 0.00 |
| Linear | 15 | 3.87 ± 0.30 | 3.60 ± 0.51 | 4.13 ± 0.64 | 3.87 ± 0.35 | 8.20 ± 2.11 | 93% | 7,812 ± 1,018 | 12.59 ± 2.74 | 0.00 |
| Feedback | 15 | 3.87 ± 0.39 | 3.47 ± 0.64 | 4.33 ± 0.62 | 3.80 ± 0.41 | 8.07 ± 2.71 | 93% | 9,313 ± 2,935 | 14.23 ± 4.45 | 1.27 ± 0.46 |

Values are mean ± SD. Latency excludes rate-limit backoff.

### Paired comparison by topic

Differences computed per topic, with a 95% bootstrap confidence interval (5,000 resamples over topics, fixed seed). "Higher/lower" counts topics where the first variant scored above or below the second.

| Comparison | Metric | Mean difference | 95% CI | Higher / lower |
|---|---|---|---|---|
| Linear - Baseline | Quality | -0.16 | [-0.36, +0.04] | 3 / 7 |
| Feedback - Baseline | Quality | -0.16 | [-0.38, +0.07] | 4 / 7 |
| Feedback - Linear | Quality | 0.00 | [-0.16, +0.16] | 4 / 4 |
| Linear - Baseline | Unverified claims | +7.07 | [+6.07, +8.07] | 15 / 0 |
| Feedback - Baseline | Unverified claims | +6.93 | [+5.80, +8.20] | 15 / 0 |
| Feedback - Linear | Unverified claims | -0.13 | [-1.60, +1.13] | 5 / 5 |

### Cost-effectiveness versus baseline

| Variant | Quality change | Extra tokens | Change per +1,000 tokens |
|---|---|---|---|
| Linear | -0.16 | 7,193 | -0.022 |
| Feedback | -0.16 | 8,694 | -0.018 |

### Feedback loop behaviour
- Approved: 100% of runs.
- More than one review round: 27% of runs (mean 1.27 rounds).

### Latency noise
32 of 45 runs hit at least one rate-limit retry, adding 1,155 s of backoff in total. This is excluded from the latency column.

## 3. Findings

**F1. No detectable quality gain from multi-agent orchestration.** Quality is lower for both pipelines by 0.16, but the intervals include zero, so this is a null result, not evidence that the baseline is better. A large gain is unlikely; a small one cannot be excluded at n = 15.

**F2. Cost is an order of magnitude higher.** The linear pipeline used about 13x the baseline's tokens and about 10x its latency. The feedback pipeline used about 15x and 11x.

**F3. The pipelines produce far more specific, unverifiable claims.** About 7 extra specific statistics or attributions per post, higher on all 15 topics. The interval is far from zero. This is a count of claims, not of errors, but none can be verified by the system.

**F4. The feedback loop works mechanically but adds no measurable value.** It triggered in 27% of runs and every run ended approved. Quality and claim counts match the linear pipeline, with about 20% more tokens. The Reviewer checks consistency with notes from the same model, so it cannot catch fabricated notes (see the grounding limitation).

**F5. Earlier latency anomaly is consistent with rate limiting.** With backoff excluded, feedback was 14.2 s against 12.6 s for linear. Backoff accounted for 1,155 s across the run. This supports, but does not prove, rate limiting as the cause.

**F6. Hypothesis (untested): the pipelines add claims because the Writer is told to use only the research notes.** Testing it would mean varying the Writer prompt or limiting the number of facts passed in.

## 4. Methodology correction

The first benchmark pass gave the baseline a weaker prompt than the Writer agent: no instruction for a hook, short paragraphs, takeaway, or closing question. Results from that pass (n = 13-14 per variant):

| Variant | Quality | Hook | Compliant |
|---|---|---|---|
| Baseline | 3.71 | 3.00 | 0% |
| Linear | 3.87 | 3.62 | 92% |
| Feedback | 3.85 | 3.38 | 92% |

This made the pipeline look better on hook quality and made the baseline fail the closing-question check. The baseline was given the same format and length instructions as the Writer and the baseline runs were repeated. The advantage disappeared (section 2). The first pass is preserved in `docs/results/benchmark_v1_weak_baseline.md`.

Lesson: a control must differ from the treatment only in the thing under test.

## 5. Limitations and threats to validity

| Threat | Status |
|---|---|
| Small sample (15 topics, 1 repeat) | Intervals are wide; small effects cannot be excluded. More topics and repeats would narrow them |
| LLM judge bias (length, style, self-preference) | Mitigated by blind, shuffled, fixed-rubric judging. Not eliminated |
| Judge not validated against humans | Not yet done. Hand-score a sample of about 10 posts and report agreement |
| Claims are counted, not verified | By design; no retrieval tool exists yet. Phase 4 addresses this |
| Single provider, model, and format | Results apply to LinkedIn-style posts on one model family |
| Rate-limit noise | Backoff excluded from latency; runs interleaved and shuffled |
| Repeats of the same topic are not independent | Only one repeat used; paired analysis is over topics |

## 6. Phase 4 experiment

Add retrieval-based fact checking and re-run the identical benchmark. The headline result is the change in unsupported claims, alongside the added cost and latency. Reasoning: this benchmark shows that more agents do not fix grounding, so the next intervention targets grounding directly.

## 7. Reproduce

```bash
python -m evals.runner --repeats 1
python -m evals.judge
python -m evals.report
python -m evals.paired
```

The runner and judge are resumable; rerunning fills in missing items only.