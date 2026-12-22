# Roadmap

Each phase has a goal, deliverables, an exit criterion, and a Git tag.

| Phase | Goal | Status | Tag |
|---|---|---|---|
| 0 | Project scaffold | ✅ Done | |
| 1 | Baseline + linear pipeline | ✅ Done | `v0.1-linear` |
| 2 | Feedback loop | ✅ Done | `v0.2-feedback-loop` |
| 3 | Benchmark and evaluation | ✅ Done | `v0.3-evals` |
| 4 | Grounding and differentiating features | ⏳ Next | `v0.4-*` |
| 5 | Packaging and write-up | ⏳ Planned | `v1.0` |

---

## Phase 0: Scaffold ✅
Folder layout, virtual environment, `.gitignore`, `.env.example`, `requirements.txt`.

## Phase 1: Baseline and linear pipeline ✅
Single-prompt baseline; four agents wired in a fixed-order LangGraph; per-call latency and token capture.

## Phase 2: Feedback loop ✅
Reviewer agent with JSON verdict; conditional edge back to the Writer; round cap of 3; fail-closed parsing.

## Phase 3: Benchmark and evaluation ✅
Retry/backoff with visible retries, forced-rejection tests, 15-topic benchmark, resumable runner, blind LLM judge, paired bootstrap analysis, and results report.

**Outcome:** no detectable quality gain from the pipelines, 13-15x token cost, and about 7 more unverified claims per post. The feedback loop triggered in 27% of runs but added no measurable value over the linear pipeline. See [EXPERIMENTS](EXPERIMENTS.md).

**Carried forward:** judge-versus-human agreement has not yet been measured (hand-score about 10 posts).

## Phase 4: Grounding and differentiating features ⏳
The Phase 3 results change the priority order: more agents did not improve quality and made grounding worse, so the next work targets grounding directly.

1. **Retrieval-based fact checking.** A tool-using node (Tavily or DuckDuckGo) retrieves sources; the Reviewer must cite evidence for each specific claim and reject unsupported ones. Re-run the identical benchmark and report the change in unsupported claims, cost, and latency.
2. **Writer ablation.** Test the hypothesis that "use only the notes" causes claim over-packing by limiting how many facts reach the Writer.
3. **Parallel fan-out.** One idea produces a LinkedIn post, an X thread, and a blog intro concurrently.
4. **Human-in-the-loop approval.** Pause before publishing with a LangGraph interrupt and checkpointer.
5. **Model routing.** Smaller model for cheap steps; report cost per post.
6. **Judge validation.** Hand-score a sample and report agreement with the LLM judge; use a different judge model.
7. **Observability.** Per-node tracing (LangSmith or Langfuse free tier).
8. **Optional publishing.** Official LinkedIn "Share" API behind the approval gate.

**Exit criterion:** feature 1 implemented with a before/after benchmark; at least two of features 3-5 implemented.

## Phase 5: Packaging and write-up ⏳
FastAPI endpoint, Streamlit demo, Dockerfile, tests in CI, architecture diagram, final results section, short demo recording.
**Exit criterion:** a reviewer can clone, run the demo in under 5 minutes, and read the evaluation without help.