# Roadmap

| Phase | Goal | Status | Tag |
|---|---|---|---|
| 0 | Project scaffold | ✅ Done | |
| 1 | Baseline + linear pipeline | ✅ Done | `v0.1-linear` |
| 2 | Feedback loop | ✅ Done | `v0.2-feedback-loop` |
| 3 | Benchmark and evaluation | ✅ Done | `v0.3-evals` |
| 4a-c | Grounded pipeline and grounding evaluation | ✅ Done | `v0.4-grounding` |
| 4d | Human-approval checkpoint | ⏳ Next | |
| 5 | Packaging and final write-up | ⏳ Planned | `v1.0` |

## Completed phases (summary)

- **Phase 1-2:** baseline, linear pipeline, reviewer verdict with a bounded feedback loop.
- **Phase 3:** retry/backoff, forced-rejection tests, 15-topic benchmark, blind judge, paired bootstrap analysis. Outcome: multi-agent orchestration alone gave no quality gain at 13-15x the tokens.
- **Phase 4a-c:** web-search Researcher, independent evidence pool, claim-level verifier. Outcome: grounding raised independently supported claims from about 0.1-0.4 to about 4.0 per post, at a cost of about 0.44 quality points. See [EXPERIMENTS](EXPERIMENTS.md).

## Phase 4d: Human-approval checkpoint ⏳
Pause before publishing using a LangGraph `interrupt` and checkpointer; resume on approval or rejection with feedback.
**Exit criterion:** a run can pause, be inspected, and resume, with a test covering both paths.

## Phase 5: Packaging and write-up ⏳
FastAPI endpoint, Dockerfile, CI running the tests, final README, v1.0 tag.
**Exit criterion:** a reviewer can clone, run, and read the evaluation without help.

## Open items
- Validate the LLM judge and verifier against hand-scored samples and report agreement.
- Review claims the verifier labelled contradicted.
- Add more topics and repeats to narrow the confidence intervals.

## Future work (out of scope for v1.0)
- Parallel multi-platform fan-out (LinkedIn post, X thread, blog intro)
- Model routing for cost reduction
- Page fetching instead of snippets-only evidence
- Official LinkedIn "Share" API behind the approval gate
- Tracing with LangSmith or Langfuse