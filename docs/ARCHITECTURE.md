# Architecture

This document describes how the system is built and how data and control flow through it. For the reasoning behind each choice, see [DESIGN_DECISIONS.md](DESIGN_DECISIONS.md).

## 1. Design goals

1. **Orchestration is the product.** Control flow (ordering, branching, looping, termination) should be explicit and inspectable, not hidden inside prompts.
2. **Everything is measurable.** Every LLM call records latency and token usage so architectures can be compared on cost, not just on how the output reads.
3. **Controlled comparison.** The same topic runs through a baseline, a linear pipeline, and a feedback pipeline so differences can be attributed to architecture.
4. **Swappable parts.** The model/provider, agents, and graph wiring are separated so each can change independently.

## 2. System overview

```mermaid
flowchart TB
    M[main.py] --> B[baseline.py]
    M --> L[linear.py graph]
    M --> FB[feedback.py graph]
    B --> C[call_llm]
    L --> A[agents/*]
    FB --> A
    A --> C
    C --> LLM[llm.py → Groq-hosted model]
    C --> MET[(metrics list in state)]
```

Layers:

| Layer | Files | Responsibility |
|---|---|---|
| Entry | `main.py` | Runs each variant on a topic, summarizes metrics, saves JSON |
| Orchestration | `app/graphs/*` | Declares nodes and edges; owns control flow |
| Agents | `app/agents/*` | One role per file: prompt + a function from state to state update |
| Infrastructure | `app/agents/base.py`, `app/llm.py` | LLM call, timing, token accounting, model configuration |
| Schema | `app/state.py` | The contract every node reads and writes |

## 3. Shared state

All agents communicate through one typed dictionary rather than calling each other. A node receives the full state and returns only the keys it changes; LangGraph merges the update.

| Field | Type | Written by | Read by |
|---|---|---|---|
| `topic` | str | caller | Researcher, Writer |
| `research_notes` | str | Researcher | Writer, Fact-Checker, Reviewer |
| `draft` | str | Writer | Editor |
| `edited_draft` | str | Editor | Fact-Checker, Reviewer, Writer (on revision) |
| `final_post` | str | Fact-Checker (linear) / Reviewer (feedback) | caller |
| `approved` | bool | Reviewer | routing function |
| `issues` | list[str] | Reviewer | Writer (on revision) |
| `revision_count` | int | Reviewer | routing function |
| `metrics` | list[dict] | every agent | caller |

`metrics` uses an **append reducer** (`Annotated[list, operator.add]`). Without it, each node's metrics would overwrite the previous node's. With it, every node returns `{"metrics": [one_record]}` and LangGraph concatenates them.

## 4. Agents

| Agent | Input | Output | Temp | Role |
|---|---|---|---|---|
| Researcher | topic | `research_notes` | 0.3 | 5-7 factual bullets; numbers must be tagged `[unverified]` unless highly confident |
| Writer | notes (+ prior draft and issues on revision) | `draft` | 0.7 | LinkedIn post: hook, short paragraphs, takeaway, closing question, ≤200 words |
| Editor | draft | `edited_draft` | 0.3 | Clarity, tone, cliché removal; facts unchanged |
| Fact-Checker (linear) | notes + edited draft | `final_post` | 0.0 | Removes or softens claims unsupported by notes |
| Reviewer (feedback) | notes + edited draft | `approved`, `issues` | 0.0 | Returns a strict JSON verdict; rejects unsupported claims or >200 words |

Temperature is set per role: higher for the creative Writer, zero for the judging agents so verdicts are as repeatable as possible.

Every agent has the same shape:

```python
def some_agent(state):
    text, metric = call_llm("some_agent", SYSTEM_PROMPT, user_prompt, temperature=...)
    return {"some_field": text, "metrics": [metric]}
```

## 5. Orchestration

### 5.1 Linear graph (`graphs/linear.py`)

Five unconditional edges: `START → researcher → writer → editor → fact_checker → END`. Control flow is fixed; the number of LLM calls is always 4.

### 5.2 Feedback graph (`graphs/feedback.py`)

```mermaid
flowchart LR
    S((START)) --> R[researcher]
    R --> W[writer]
    W --> E[editor]
    E --> V[reviewer]
    V -->|route_after_review| D{approved OR rounds ≥ 3?}
    D -- yes --> X((END))
    D -- no --> W
```

The only difference from the linear graph is one conditional edge:

```python
def route_after_review(state):
    if state.get("approved") or state.get("revision_count", 0) >= MAX_ROUNDS:
        return END
    return "writer"
```

On a rejection the Writer receives the previous edited draft plus the Reviewer's `issues` list and is instructed to fix each one. The revised draft passes through the Editor and Reviewer again.

### 5.3 Termination guarantees

A loop with an LLM-decided exit can run forever, so termination does not depend on the model agreeing:

- `revision_count` increments every time the Reviewer runs.
- The router ends the run when `revision_count >= MAX_ROUNDS` (currently 3), approved or not.
- Worst case is therefore `1 (research) + 3 × (write + edit + review)` = **10 LLM calls**.

On a forced exit the pipeline returns the best available draft with `approved = False` and the outstanding `issues`, so the caller can tell the difference.

### 5.4 Fail-closed verdict parsing

The Reviewer is asked for JSON only. The parser strips code fences, extracts the first `{...}` block, and loads it. If that fails for any reason, the verdict defaults to **rejected** with an explanatory issue. A malformed model reply can therefore cause an extra revision round but can never silently approve a post.

## 6. Instrumentation

All LLM calls go through `call_llm()` in `app/agents/base.py`, which:

1. Builds the client via `get_llm(temperature)`.
2. Times the call with `time.perf_counter()`.
3. Reads `usage_metadata` from the response (input, output, total tokens).
4. Returns `(text, metric_record)`.

A metric record looks like:

```json
{"agent": "writer", "latency_s": 3.46, "input_tokens": 631, "output_tokens": 1353, "total_tokens": 1984}
```

`main.py` aggregates the list into calls, total tokens, and total latency per variant. Because the baseline also uses `call_llm`, all three variants are measured identically.

## 7. Configuration

| Variable | Purpose |
|---|---|
| `GROQ_API_KEY` | Provider credential (stored in `.env`, never committed) |
| `MODEL_NAME` | Model ID served by the provider; changeable without code edits |

`app/llm.py` is the only place that knows about the provider, so switching providers means editing one file.

## 8. Extension points

| Planned feature | Where it plugs in |
|---|---|
| Web-search fact-checking | New tool-using node between Editor and Reviewer; Reviewer verifies against retrieved sources |
| Parallel multi-platform output | Fan-out edges from Editor to per-platform Writer nodes, joined at the end |
| Human approval | LangGraph `interrupt` + checkpointer before the END node |
| Model routing | `get_llm()` accepts a per-agent model name |
| LinkedIn publishing | Final node behind the approval checkpoint |
| Retry/backoff | Inside `call_llm()`, so every agent benefits |

---

## 9. Phase 3-4 additions

**State.** `sources` (list of `{title, url, snippet}`) was added. The grounded Researcher fills it; other variants leave it empty.

**Retrieval.** `app/tools/search.py` wraps the `ddgs` metasearch library and never raises: failures return an empty list. Search time is recorded as its own metric step (`agent: "search"`, zero tokens), so latency includes it while LLM-call counts do not.

**Grounded Researcher.** Runs three queries, deduplicates URLs, excludes forum and social sites, keeps up to 8 snippets, and asks the model to write 5-7 bullets using only facts in the snippets, each tagged with a source domain. With no results it falls back to qualitative notes.

**Graph builder.** `build_feedback_graph(researcher=None)` resolves the researcher at call time. `build_grounded_graph()` is the same graph with the grounded Researcher, so the two pipelines differ in one node. Resolving at call time (not as a default argument) keeps tests that patch the module attribute working.

**Evaluation harness.**

```
topics.json -> runner -> raw results (append-only JSONL, resumable)
raw results -> judge (blind, shuffled) -> quality scores
topics -> evidence.py -> independent evidence pool (cached)
raw results + evidence -> grounding.py -> claim labels with citations
reports: report.py, paired.py, grounding_report.py, numeric_claims.py
```

Each stage reads and writes files, so any stage can be re-run with a new rubric, model, or evidence set without regenerating the posts.

---

## 10. Phase 4d-5 additions: approval and service

**Approval graph (`app/graphs/approval.py`).** The grounded pipeline plus a `human_approval` node. After the Reviewer loop ends (approved or round cap), control passes to `human_approval`, which pauses via `interrupt()`.

```mermaid
flowchart LR
    R[Reviewer] -->|approved or max rounds| H{human_approval}
    R -->|rejected| W[Writer]
    H -->|approved, or 2 human rounds used| E((END))
    H -->|rejected + feedback| W
```

State fields added: `human_approved`, `human_rounds`. A human rejection sets `issues` to the feedback, increments `human_rounds`, and resets `revision_count` so the Reviewer gets fresh rounds.

**Persistence.** The graph is compiled with a `MemorySaver` checkpointer. Each request runs under a `thread_id`; `get_state(...).next` is non-empty while paused.

**Service (`app/api.py`).**

| Endpoint | Behaviour |
|---|---|
| `POST /posts` | New `thread_id`, run until the interrupt, return the view |
| `GET /posts/{id}` | `awaiting_approval`, `approved`, or `rejected`, plus post, sources, usage |
| `POST /posts/{id}/decision` | Resume with `{approved, feedback}`; returns 409 if not awaiting approval |
| `GET /health` | Liveness |

**Packaging.** The `Dockerfile` installs requirements and serves `app.api:app` with uvicorn. `.github/workflows/ci.yml` runs the tests and builds the image. Secrets are passed at runtime with `--env-file` and excluded from the image by `.dockerignore`.