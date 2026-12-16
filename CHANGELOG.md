# Changelog

All notable changes are documented here. Versions correspond to Git tags.
Format loosely follows [Keep a Changelog](https://keepachangelog.com/).

## [Unreleased] - Phase 3 (feat/evals)

### Planned
- LLM-as-judge with a blind, fixed rubric (hook, clarity, tone, factual grounding)
- Deterministic compliance checks (word count, hashtag count, closing question)
- Benchmark runner over a fixed topic set with repeats and mean ± SD reporting
- Per-call timestamps to diagnose feedback-pipeline latency
- Forced-rejection test to verify the feedback loop
- Retry/backoff in `call_llm`

## [v0.2-feedback-loop]

### Added
- `Reviewer` agent returning a JSON verdict (`approved`, `issues`)
- `graphs/feedback.py`: conditional edge routing rejected drafts back to the Writer
- `MAX_ROUNDS = 3` cap guaranteeing termination (worst case 10 LLM calls)
- Fail-closed verdict parsing (invalid JSON is treated as a rejection)
- State fields: `approved`, `issues`, `revision_count`
- Feedback pipeline results in `main.py` output and `outputs/last_run.json`

### Changed
- Writer now accepts the previous draft and reviewer issues on revision
- Researcher prompt tightened: numbers tagged `[unverified]`, no invented statistics
- Reviewer prompt extended to reject posts relying on `[unverified]` numbers

### Known issues
- Prompt-only grounding mitigation was insufficient: a post with multiple unverifiable statistics was approved in round 1 (see `docs/EXPERIMENTS.md`, F3)
- Feedback pipeline latency was ~3x the linear pipeline at equal call counts; cause undiagnosed (F4)
- Rejection path not yet observed in real runs (F2)

## [v0.1-linear]

### Added
- Project scaffold, `.gitignore`, `.env.example`, `requirements.txt`
- `call_llm()` wrapper capturing latency and token usage for every call
- Single-prompt baseline (`graphs/baseline.py`)
- Four agents: Researcher, Writer, Editor, Fact-Checker
- Fixed-order LangGraph pipeline (`graphs/linear.py`)
- Shared typed state with an append reducer for metrics
- `main.py` running baseline and pipeline with a metrics summary

### Fixed
- Default model returned 404 after being retired by the provider; model name now configured via `MODEL_NAME` in `.env`