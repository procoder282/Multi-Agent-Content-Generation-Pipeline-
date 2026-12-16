# Experiments and Evaluation

This document records what has been observed so far, how far those observations can be trusted, and how the Phase 3 benchmark will replace them with proper measurements.

## 1. Status of the evidence

All results below come from **single manual runs** (n = 1 per topic) on a free-tier API. LLM output is non-deterministic and free-tier latency is noisy, so these numbers show direction and orders of magnitude only. They are **not** benchmark results, and no quality claims are made from them.

## 2. Observed runs

Cost and latency per variant. Token counts are the sum of input and output tokens across all calls.

| Run | Topic | Variant | LLM calls | Tokens | Latency (s) |
|---|---|---|---|---|---|
| A | changing job markets | Baseline | 1 | 370 | 1.27 |
| A | changing job markets | Linear | 4 | 5,335 | 10.02 |
| B | GATE and placements (run 1) | Baseline | 1 | 430 | 1.45 |
| B | GATE and placements (run 1) | Linear | 4 | 6,844 | 12.86 |
| B | GATE and placements (run 1) | Feedback | 4 | 7,165 | 46.46 |
| C | GATE and placements (run 2) | Baseline | 1 | 457 | 1.87 |
| C | GATE and placements (run 2) | Linear | 4 | 8,851 | 21.61 |
| C | GATE and placements (run 2) | Feedback | 4 | 9,415 | 61.47 |

Derived ratios versus the baseline:

| Run | Linear tokens | Feedback tokens | Linear latency | Feedback latency |
|---|---|---|---|---|
| A | 14.4x | n/a | 7.9x | n/a |
| B | 15.9x | 16.7x | 8.9x | 32.0x |
| C | 19.4x | 20.6x | 11.6x | 32.9x |

Per-agent breakdown (run A, linear) shows where the cost goes: the Writer used about 37% of tokens (1,984 of 5,335) and the Fact-Checker about 34% (1,790), because both receive and produce long text. The Researcher was the cheapest step.

## 3. Findings

### F1. Multi-agent orchestration is expensive
Across runs, the pipelines used roughly 14-21x the tokens of the baseline. Cost grows because each agent re-reads upstream text and re-emits a full draft. Whether the quality gain justifies this is the central question for Phase 3.

### F2. The feedback loop has not yet been exercised
In every feedback run so far the Reviewer approved on round 1. The loop's mechanics (routing, revision prompt, round cap) are implemented but not yet observed handling a rejection. A topic set that provokes rejections, and a test that injects a known-bad draft, are planned so the loop is verified rather than assumed.

### F3. Fluent output can still be unverifiable (key finding)
Outputs on the GATE topic contained specific statistics and attributions to named surveys or studies. We could not verify them and treat them as unreliable. A prompt-only mitigation (tagging numbers `[unverified]`, telling the Reviewer to reject them) did not prevent a post with multiple specific figures being approved in round one.

Why the architecture allows this:
- Agents have no retrieval tool, so "research" is model recall.
- The Reviewer compares the post to the Researcher's notes. If the notes contain a fabricated figure, the post and the notes agree, and the Reviewer approves.
- The loop therefore enforces **consistency**, not **truth**.

This is the strongest argument for adding tool-based verification in Phase 4, and it will be quantified in Phase 3.

### F4. Feedback latency anomaly (unexplained)
The feedback pipeline makes the same number of calls as the linear one (4 when approved in round 1) yet took roughly 3x longer in runs B and C. Plausible causes: provider rate-limit waits or retries, queueing on the free tier, or longer Reviewer output. This has not been diagnosed. The benchmark will log per-call timestamps and run repeats so the cause can be separated from noise before any latency conclusion is drawn.

## 4. Phase 3 evaluation design

### 4.1 Research questions
1. Does the linear pipeline beat the baseline on quality, and by how much per extra token?
2. Does the feedback loop beat the linear pipeline, and how often does it actually trigger?
3. How often does each variant produce unsupported factual claims?

### 4.2 Conditions
Baseline, Linear, Feedback, each run with identical topic, model, and output constraints (≤200 words).

### 4.3 Topic set
15-20 topics across categories so results are not specific to one domain: career/education, technology trends, competitive programming, opinionated or controversial claims, and statistic-heavy topics (to stress grounding).

### 4.4 Repeats
Each topic × condition is run 3 times. Report mean and standard deviation, not single values.

### 4.5 Metrics

| Metric | Definition | Source |
|---|---|---|
| Hook quality | 1-5 rubric score | LLM judge |
| Clarity and flow | 1-5 | LLM judge |
| Tone fit for LinkedIn | 1-5 | LLM judge |
| **Factual grounding** | Count of specific numeric or named-source claims in the post that are not supported by any provided source | LLM judge, spot-checked by hand |
| Constraint compliance | ≤200 words, ≤3 hashtags, closing question present | Deterministic code |
| Total tokens | Sum across calls | `call_llm` metrics |
| Total latency | Sum across calls | `call_llm` metrics |
| Revision rounds | Reviewer runs per post | State |
| Cost-effectiveness | Quality gain per additional 1,000 tokens vs baseline | Derived |

### 4.6 Judge design and its risks
- The judge sees posts **blind** (no variant label) and in randomized order.
- Where possible the judge uses a **different model** from the generator to reduce self-preference bias.
- The rubric is fixed and written down before any run.
- The author hand-scores a sample (about 10 posts) to check judge agreement.

### 4.7 Threats to validity

| Threat | Mitigation |
|---|---|
| LLM judge bias (favors longer or more formal text) | Length constraint; blind, shuffled presentation; human spot-check |
| Non-determinism | Repeats, report mean ± SD |
| Rate-limit-driven latency noise | Per-call timestamps; run variants interleaved rather than back to back |
| Topic selection bias | Diverse topic categories fixed in advance |
| Judge cannot verify facts either | Grounding counted as unsupported claims relative to provided sources, with manual spot-check; real verification arrives in Phase 4 |

## 5. Phase 4 experiment (planned)
Add a retrieval-based fact-checking step and re-run the identical benchmark. The headline result to report is the change in unsupported-claim rate, alongside the added cost and latency.

## 6. How to reproduce the current numbers

```bash
python main.py "your topic"
# metrics saved to outputs/last_run.json
```

Checkout the relevant tag first (`v0.1-linear` or `v0.2-feedback-loop`) to reproduce a specific phase.