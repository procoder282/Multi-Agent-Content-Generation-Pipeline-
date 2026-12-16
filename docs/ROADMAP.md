# Roadmap

Each phase has a goal, deliverables, an exit criterion that decides when it is done, and a Git tag marking the result.

| Phase | Goal | Status | Tag |
|---|---|---|---|
| 0 | Project scaffold | ✅ Done | |
| 1 | Baseline + linear pipeline | ✅ Done | `v0.1-linear` |
| 2 | Feedback loop | ✅ Done | `v0.2-feedback-loop` |
| 3 | Benchmark and evaluation | 🔄 In progress | `v0.3-evals` |
| 4 | Differentiating features | ⏳ Planned | `v0.4-*` |
| 5 | Packaging and write-up | ⏳ Planned | `v1.0` |

---

## Phase 0: Scaffold ✅
**Deliverables:** folder layout, virtual environment, `.gitignore`, `.env.example`, `requirements.txt`.
**Exit criterion:** repository clones and installs cleanly; no secrets tracked.

## Phase 1: Baseline and linear pipeline ✅
**Deliverables:** single-prompt baseline; four agents (Researcher, Writer, Editor, Fact-Checker) wired in a fixed-order LangGraph; per-call latency and token capture.
**Exit criterion:** `python main.py "<topic>"` produces both outputs and a metrics summary.

## Phase 2: Feedback loop ✅
**Deliverables:** Reviewer agent with JSON verdict; conditional edge back to the Writer; revision-aware Writer prompt; round cap of 3; fail-closed verdict parsing.
**Exit criterion:** feedback graph runs end to end and terminates.
**Open item carried forward:** the rejection path has not yet been observed organically (see EXPERIMENTS F2); a forced-rejection test is part of Phase 3.

## Phase 3: Benchmark and evaluation 🔄
**Deliverables:**
- Fixed topic set (15-20 topics, diverse categories)
- Blind LLM-judge with a written rubric, including a factual-grounding score
- Deterministic compliance checks (length, hashtags, closing question)
- Benchmark runner producing a results table (mean ± SD, 3 repeats per cell)
- Per-call timestamps to diagnose the feedback latency anomaly
- Test that injects a bad draft to verify the loop actually rejects and revises
- Simple retry/backoff in `call_llm`

**Exit criterion:** a results table in the README comparing Baseline, Linear, and Feedback on quality, grounding, cost, latency, and revision rounds, with limitations stated.

## Phase 4: Differentiating features ⏳
Ordered by value for an orchestration-focused project:

1. **Web-search fact-checker.** A tool-using node (Tavily or DuckDuckGo) verifies claims against retrieved sources; Reviewer rejects unsupported claims. Re-run the Phase 3 benchmark to quantify the grounding improvement.
2. **Parallel fan-out.** One idea produces a LinkedIn post, an X thread, and a blog intro concurrently, then joins results; demonstrates parallel branches and reducer-safe state.
3. **Human-in-the-loop approval.** Pause before publishing using a LangGraph interrupt and checkpointer; resume on approval.
4. **Brand-voice configuration.** YAML file defining persona, tone, and banned phrases read by Writer and Editor.
5. **Model routing.** Smaller model for cheap steps, larger for the Writer; report cost per post.
6. **Observability.** Per-node tracing (LangSmith or Langfuse free tier).
7. **Optional publishing.** Official LinkedIn "Share" API behind the approval gate (OAuth 2.0). No unofficial automation.

**Exit criterion:** at least features 1-3 implemented, each with a before/after measurement.

## Phase 5: Packaging and write-up ⏳
**Deliverables:** FastAPI endpoint, small Streamlit demo, Dockerfile, tests in CI, architecture diagram, final results section, short demo recording.
**Exit criterion:** a reviewer can clone, run the demo in under 5 minutes, and read the evaluation without help.