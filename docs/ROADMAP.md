# Roadmap

| Phase | Goal | Status | Tag |
|---|---|---|---|
| 0 | Project scaffold | ✅ Done | |
| 1 | Baseline + linear pipeline | ✅ Done | `v0.1-linear` |
| 2 | Feedback loop | ✅ Done | `v0.2-feedback-loop` |
| 3 | Benchmark and evaluation | ✅ Done | `v0.3-evals` |
| 4 | Grounded pipeline, grounding evaluation, human approval | ✅ Done | `v0.4-grounding`, `v1.0.0` |
| 5 | Packaging: API, Docker, CI, final write-up | ✅ Done | `v1.0.0` |

## Outcomes

- **Phase 3:** multi-agent orchestration alone gave no quality gain at 13-15x the tokens.
- **Phase 4:** retrieval grounding raised independently supported claims from about 0.1-0.4 to about 4.0 per post, at a cost of about 0.44 quality points. A human-approval checkpoint (LangGraph interrupt and checkpointer) gates publishing.
- **Phase 5:** FastAPI service, Dockerfile, and CI that runs the tests and builds the image.

See [EXPERIMENTS](EXPERIMENTS.md) for the evidence.

## Open items
- Validate the LLM judge and verifier against hand-labelled samples and report agreement.
- Add more topics and repeats to narrow the confidence intervals.

## Future work
- Persistent checkpointer (SQLite or Postgres) and background jobs for the service
- Authentication
- Parallel multi-platform fan-out
- Model routing for cost reduction
- Full-page retrieval instead of snippets
- Official LinkedIn "Share" API behind the approval gate
- Tracing with LangSmith or Langfuse