# Changelog

All notable changes are documented here. Versions correspond to Git tags.
Format loosely follows [Keep a Changelog](https://keepachangelog.com/).

## [v1.0.0]

### Added
- `app/graphs/approval.py`: grounded pipeline with a human-approval checkpoint (LangGraph `interrupt` + checkpointer); human rejections send feedback to the Writer, capped at 2 rounds
- `app/api.py`: FastAPI service (`POST /posts`, `GET /posts/{id}`, `POST /posts/{id}/decision`, `GET /health`)
- `human_approved` and `human_rounds` state fields
- Tests for pause, approve, reject-with-feedback, round cap, and the API flow (8 tests total, no API calls)
- `Dockerfile`, `.dockerignore`, and GitHub Actions CI (tests plus Docker build)

### Known limitations
- Pending approvals are stored in memory and lost on restart
- Requests block while the pipeline runs
- No authentication

## [v0.4-grounding]

### Added
- `app/tools/search.py`: web search tool (never raises; returns an empty list on failure)
- `app/agents/grounded_researcher.py`: researcher that writes notes only from retrieved snippets, with forum and social sources excluded
- `app/graphs/grounded.py`: grounded pipeline, built as a single-component ablation of the feedback graph
- `sources` field in shared state
- `evals/evidence.py`: independent evidence retrieval per topic, cached
- `evals/grounding.py`: claim-level verifier with required citations
- `evals/grounding_report.py`: grounding tables with paired comparisons
- `evals/numeric_claims.py`: numeric-claims-only robustness check
- Tests for the grounded researcher (deduplication, no-results fallback)

### Changed
- `build_feedback_graph` accepts a swappable researcher
- Benchmark runner, report, and paired analysis include the grounded variant; the runner counts LLM calls separately from search

### Findings
- Grounding cut unsupported claims by about 5.5 per post versus the feedback pipeline (independent evidence, 95% CI [-7.0, -4.1])
- Grounding cost about 0.44 quality points (95% CI [-0.73, -0.16]) and about 3.8 fewer specific claims per post
- Linear and feedback posts were 95-98% unsupported by independent evidence
- Verifier spot-check found generic statements being counted as claims; a numeric-claims check was added
- Numeric claims only: about 2 of 216 numbers in linear and feedback posts were independently supported, versus 60% of the grounded variant's numbers

### Fixed
- Replaced a circular grounding metric with a dual metric (all evidence versus independent only)

## [v0.3-evals]

### Added
- Retry/backoff with visible retries and richer per-call metrics
- Forced-rejection tests for the feedback loop
- 15-topic benchmark, resumable runner, blind LLM judge, report, and paired bootstrap analysis

### Changed
- Baseline prompt now has the same format constraints as the Writer (fair control)

### Findings
- No detectable quality gain from linear or feedback pipelines; 13-15x tokens; about 7 more unsupported specifics per post
- Feedback loop triggered in 27% of runs and added no measurable value over linear

## [v0.2-feedback-loop]

### Added
- Reviewer agent with JSON verdict, conditional edge to the Writer, `MAX_ROUNDS = 3`, fail-closed parsing

## [v0.1-linear]

### Added
- Scaffold, `call_llm` wrapper, baseline, four agents, linear LangGraph pipeline, shared typed state

### Fixed
- Search results with relative redirect links (e.g. `/go/v1/...`) are now dropped
- Default model returned 404 after being retired; model name moved to configuration