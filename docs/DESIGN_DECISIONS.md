# Design Decisions

Each entry records the context, the decision, the alternatives considered, and the consequences, in the style of an Architecture Decision Record (ADR). Status is *Accepted* unless noted.

---

## ADR-001: Use LangGraph for orchestration

**Context.** The project's goal is to demonstrate orchestration: ordering, branching, looping, and termination of multiple agents.

**Decision.** Use LangGraph.

**Alternatives.**
- *CrewAI*: faster to prototype and role-centric, but it abstracts control flow behind "crews" and "tasks", which makes custom loops and routing harder to express and to show.
- *Hand-rolled loop*: maximum control, but no state merging, checkpointing, or visualization, and it would reimplement what LangGraph provides.

**Consequences.** Moving from the linear to the feedback pipeline is a one-line change (a plain edge becomes a conditional edge). The graph is explicit and inspectable. The trade-off is a steeper initial learning curve (state schemas, reducers, compile step).

---

## ADR-002: Groq free tier behind a single factory

**Context.** The project must be reproducible with no paid API.

**Decision.** Use a Groq-hosted open model, configured through `MODEL_NAME`, created in one function (`app/llm.py`).

**Alternatives.** Gemini free tier; local models via Ollama; direct vendor SDK calls in each agent.

**Consequences.** Cheap and fast to iterate. Free-tier model catalogs change: our first default model returned a 404 mid-project when it was retired. This validated keeping the model name in config rather than code. Free tiers also impose rate limits, which can distort latency measurements (see EXPERIMENTS).

---

## ADR-003: Single typed shared state with an append reducer for metrics

**Context.** Agents need to pass data to each other, and every agent must contribute measurements without erasing earlier ones.

**Decision.** One `TypedDict` state. Each node returns only the keys it changes. `metrics` is `Annotated[list, operator.add]`.

**Alternatives.** Passing strings directly between function calls (breaks down with branching); a metrics side-channel such as a global list (hidden mutable state, unsafe under parallel branches).

**Consequences.** Data flow is declarative and visible in one file. The reducer is also what will make parallel fan-out safe later, since concurrent branches can append metrics without conflict.

---

## ADR-004: Route every LLM call through one wrapper

**Context.** Cost and latency comparisons are only valid if measured the same way for every variant.

**Decision.** `call_llm()` performs the call and returns `(text, metric)`. No agent calls the model directly.

**Alternatives.** Framework-level callbacks or tracing; per-agent timing code.

**Consequences.** Uniform measurement, and a single place to add retries, caching, or logging later. Limitation: token counts depend on the provider returning `usage_metadata`; missing values default to 0 and would under-report.

---

## ADR-005: Keep a single-prompt baseline as a control

**Context.** Without a baseline, "the multi-agent version is better" is an unsupported claim.

**Decision.** `baseline.py` implements the simplest possible solution using the same wrapper, model, and output constraints.

**Consequences.** Every later result is expressed relative to the baseline. This also surfaced the cost of the pipeline early: roughly 14-21x the tokens in the first runs.

---

## ADR-006: Build linear first, then add the feedback loop

**Context.** The intent is to compare architectures, not just ship the most complex one.

**Decision.** Implement and tag the linear pipeline (`v0.1-linear`) before adding the loop (`v0.2-feedback-loop`), and keep both graphs runnable side by side.

**Consequences.** Linear vs feedback is a fair comparison with the same agents and prompts except for the changes the loop requires. The cost is some duplicated wiring between the two graph files, accepted for clarity.

---

## ADR-007: Structured JSON verdict with fail-closed parsing

**Context.** A conditional edge needs a machine-readable decision, not prose.

**Decision.** The Reviewer returns `{"approved": bool, "issues": [...]}`. The parser tolerates code fences and surrounding text, and treats any parse failure as a rejection.

**Alternatives.** Free-text verdict with keyword matching (brittle); provider-native structured output (not uniformly supported across free-tier models).

**Consequences.** Failure of the model's formatting cannot cause a false approval. The price is occasional wasted revision rounds when the model emits invalid JSON.

---

## ADR-008: Bounded loop (maximum 3 review rounds)

**Context.** An LLM decides when the loop ends; it may never be satisfied.

**Decision.** A hard cap, `MAX_ROUNDS = 3`, enforced by the router independent of the verdict.

**Consequences.** Worst-case cost is bounded at 10 LLM calls per run. On a forced exit the output is returned with `approved = False` so downstream code can treat it differently.

---

## ADR-009: Per-role temperature

**Decision.** Writer at 0.7 for varied phrasing; Researcher and Editor at 0.3; Fact-Checker and Reviewer at 0.0.

**Consequences.** Judging steps are as repeatable as the provider allows. Creative variance is confined to the one agent that needs it.

---

## ADR-010: Git workflow and secrets hygiene

**Decision.** Trunk-style `main` kept working and tagged at milestones; feature branches for new phases; conventional commit messages; `.env` gitignored with `.env.example` committed as a template.

**Consequences.** Version tags (`v0.1`, `v0.2`, ...) map one-to-one to the experimental conditions in the write-up, so any reported result can be reproduced by checking out its tag.

---

## ADR-011: Treat factual grounding as a measured problem, not a silent fix (Accepted, partially mitigated)

**Context.** Early outputs contained specific statistics (counts, percentages, named surveys) that could not be verified. Agents had no tools, so facts came from model memory, and the Reviewer compared the post to notes from the same model, which checks consistency rather than truth.

**Mitigation attempted.** The Researcher prompt was tightened to tag numbers `[unverified]` and avoid invented statistics; the Reviewer was told to reject posts relying on tagged numbers.

**Outcome.** In a follow-up run the post still contained multiple specific figures attributed to named sources and was approved in round one. The prompt-only mitigation is therefore **insufficient**.

**Decision.** Do not hide this. Measure it in Phase 3 (a *factual grounding* score counting unsupported claims per post) and fix it in Phase 4 with retrieval-based verification, then re-run the benchmark to quantify the improvement.

**Consequences.** The repository documents a real failure mode with before/after evidence, which is more useful than a pipeline that merely appears to work.

---

## ADR-012: Give the baseline the same format constraints as the treatment (Accepted)

**Context.** The first benchmark pass used a baseline prompt without the Writer's format rules. The pipelines looked better on hook quality, and the baseline failed the closing-question check.

**Decision.** The control receives the same hook, paragraph, takeaway, question, length, and hashtag instructions as the Writer. It differs only in lacking research, editing, and review.

**Consequences.** The apparent hook advantage disappeared. The first pass is kept as `benchmark_v1_weak_baseline.md` for the record.

---

## ADR-013: Fix grounding with retrieval, as a single-component ablation (Accepted; supersedes the prompt-only mitigation in ADR-011)

**Context.** A prompt-only mitigation did not stop unverifiable statistics. The root cause was a Researcher working from model memory.

**Decision.** Add a Researcher that runs web searches and writes notes only from retrieved snippets. Build it by making the feedback graph's researcher swappable, so the grounded pipeline differs from the feedback pipeline in exactly one node.

**Alternatives.** Adding a separate verification node after the Editor (more complexity, more tokens, and it leaves the root cause in place); fetching full pages (richer evidence but slower and more fragile).

**Consequences.** A clean causal comparison. Costs: higher latency from search, and less specific posts.

---

## ADR-014: Evaluate grounding against an independent evidence pool with a dual metric (Accepted)

**Context.** Checking grounded posts against the snippets they were written from is circular.

**Decision.** Retrieve a separate evidence set per topic with different queries. Report two metrics: support against all evidence, and support against independent evidence only. Conclusions use the independent metric.

**Consequences.** The headline result does not depend on the grounded variant's own sources. Cost: extra retrieval, and independent evidence can miss true claims.

---

## ADR-015: Verifier must cite evidence; uncited "supported" labels are downgraded (Accepted)

**Decision.** A "supported" label counts only if it cites at least one valid evidence id; otherwise code downgrades it to "unsupported". Unparseable output is skipped, never guessed.

**Consequences.** Limits lenient labelling. A spot-check still showed generic statements being extracted as claims, so a numeric-claims-only analysis was added.

---

## ADR-016: Exclude forum and social sources from retrieval (Accepted)

**Context.** An early grounded post attributed data to a Reddit thread.

**Decision.** A blocklist (reddit, quora, social networks, video sites) is applied to both the grounded researcher and the evidence pool.

**Consequences.** Better source quality. A simple blocklist is a blunt tool; domain-quality scoring would be a later improvement.

---

## ADR-017: Search fails open; review fails closed (Accepted)

**Decision.** If search errors or returns nothing, the grounded researcher falls back to qualitative notes with no figures, so a run still completes. The Reviewer, by contrast, treats malformed output as a rejection.

**Rationale.** A missing search result degrades quality but does not create a false assurance. A malformed verdict could create one, so it must not pass.

---

## ADR-018: Human approval via LangGraph `interrupt` and a checkpointer (Accepted)

**Context.** A system that publishes under a person's name should not publish without review, and the Reviewer agent shares the generator's blind spots.

**Decision.** Add a `human_approval` node that calls `interrupt()` with the post, its sources, and the Reviewer's status. The graph is compiled with a checkpointer and run under a `thread_id`; `Command(resume=...)` continues it. A rejection carries feedback into the Writer's `issues`, resets the reviewer round counter, and loops back. Human rejections are capped at 2 rounds.

**Alternatives.** Polling a database flag from a loop (reinvents persistence); an approval step outside the graph (loses the revision path and state).

**Consequences.** The pause is durable state, not a blocked thread. The node re-runs from its start on resume, so it holds exactly one interrupt and no side effects before it. The human always sees the post, even if the Reviewer never approved it, with that status shown.

---

## ADR-019: Service design and its deliberate limits (Accepted, with known gaps)

**Decision.** A thin FastAPI layer over the approval graph: create a post (returns when paused), read status, and submit a decision. Status is derived from the checkpoint (`next` non-empty means awaiting approval). Tests swap the graph for one built from fake agents.

**Known gaps.** The checkpointer is in memory, so pending approvals are lost on restart. Requests block for the full generation time. There is no authentication or rate limiting.

**Production path.** A persistent checkpointer (SQLite or Postgres), a background job queue with a polling or webhook interface, and authentication.

---

## ADR-020: CI runs only offline tests (Accepted)

**Decision.** GitHub Actions runs the test suite, which uses fake agents and needs no API key, plus a Docker build. Benchmarks are not run in CI.

**Rationale.** Benchmarks are slow, rate-limited, non-deterministic, and need secrets. The offline tests cover routing, termination, the approval workflow, and the API contract.