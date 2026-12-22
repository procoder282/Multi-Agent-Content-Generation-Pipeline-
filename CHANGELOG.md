# Changelog

All notable changes are documented here. Versions correspond to Git tags.
Format loosely follows [Keep a Changelog](https://keepachangelog.com/).

## [Unreleased] - Phase 4

### Planned
- Retrieval-based fact checking, then re-run the benchmark to measure the change in unsupported claims
- Parallel multi-platform fan-out
- Human-in-the-loop approval before publishing

## [v0.3-evals]

### Added
- `call_llm` retry/backoff with exponential-style delays and jitter; retries and backoff time recorded per call
- Per-call metrics: `started_at`, `retries`, `retry_wait_s`
- `tests/test_feedback_loop.py`: forced-rejection tests for routing and the round cap
- `evals/topics.json`: 15 topics across 5 categories
- `evals/runner.py`: resumable, idempotent benchmark runner with shuffled variant order
- `evals/judge.py`: blind, shuffled LLM judge plus deterministic compliance checks
- `evals/report.py`: aggregate report with cost-effectiveness, loop behaviour, and latency noise check
- `evals/paired.py`: paired-by-topic comparison with bootstrap confidence intervals
- `evals/drop_variant.py`: utility to remove a variant's results before re-running
- `docs/results/benchmark_report.md` and `docs/results/benchmark_v1_weak_baseline.md`

### Changed
- Baseline prompt now carries the same format and length constraints as the Writer (fair control)
- Documentation updated with benchmark results (`docs/EXPERIMENTS.md`)

### Findings
- No detectable quality gain from the pipelines (paired difference -0.16, 95% CI [-0.36, +0.04])
- About 13x (linear) and 15x (feedback) the baseline's tokens
- About 7 more specific, unverified claims per post, higher on all 15 topics
- Feedback loop triggered in 27% of runs and added no measurable value over linear
- 32 of 45 runs hit rate-limit retries; latency anomaly consistent with rate limiting

### Fixed
- First benchmark pass used an unequal baseline prompt, which inflated the apparent pipeline advantage; corrected and re-run

## [v0.2-feedback-loop]

### Added
- `Reviewer` agent returning a JSON verdict (`approved`, `issues`)
- `graphs/feedback.py`: conditional edge routing rejected drafts back to the Writer
- `MAX_ROUNDS = 3` cap guaranteeing termination (worst case 10 LLM calls)
- Fail-closed verdict parsing (invalid JSON is treated as a rejection)
- State fields: `approved`, `issues`, `revision_count`

### Changed
- Writer accepts the previous draft and reviewer issues on revision
- Researcher prompt tightened: numbers tagged `[unverified]`, no invented statistics

## [v0.1-linear]

### Added
- Project scaffold, `.gitignore`, `.env.example`, `requirements.txt`
- `call_llm()` wrapper capturing latency and token usage
- Single-prompt baseline, four agents, fixed-order LangGraph pipeline
- Shared typed state with an append reducer for metrics

### Fixed
- Default model returned 404 after being retired by the provider; model name now configured via `MODEL_NAME`