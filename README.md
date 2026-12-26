# Multi-Agent Content Pipeline

![CI](https://github.com/procoder282/Multi-Agent-Content-Generation-Pipeline-/actions/workflows/ci.yml/badge.svg)

An orchestration-first multi-agent system that turns a one-line idea into a LinkedIn post, built with **LangGraph**. It is a controlled experiment: the same task is solved by four architectures, each measured on cost, latency, quality, and factual grounding. The best-supported variant is served as an API with a human-approval step before anything is published.

| Variant | Architecture | Purpose |
|---|---|---|
| **Baseline** | One prompt (same format rules as the Writer) | Control group |
| **Linear** | Researcher → Writer → Editor → Fact-Checker | Value of role specialization |
| **Feedback** | Researcher → Writer → Editor → Reviewer, rejection loops back to the Writer (max 3 rounds) | Value of non-linear control flow |
| **Grounded** | Feedback pipeline with a web-search Researcher that writes only from retrieved snippets | Value of retrieval |

The served pipeline is the **Grounded** variant plus a **human-approval checkpoint**.

---

## Headline results

15 topics, blind LLM judge, claim-level verifier. Full tables, paired analyses, and caveats: [EXPERIMENTS](docs/EXPERIMENTS.md).

| Variant | Quality (1-5) | Supported claims / post* | Unsupported claims / post* | Tokens | Latency (s) |
|---|---|---|---|---|---|
| Baseline | 4.02 | ~1.2 | 2.5 | ~620 | 1.3 |
| Linear | 3.87 | ~0.4 | 8.0 | ~7,800 | 12.6 |
| Feedback | 3.87 | ~0.1 | 8.7 | ~9,300 | 14.2 |
| Grounded | ≈3.4 | **~4.0** | 3.1 | ~6,800 | 33.6 |

\*Checked against independent evidence the grounded variant never saw. "Unsupported" means not found in the retrieved snippets, not false.

1. **More agents did not help.** Linear and feedback pipelines show no quality gain over a single prompt, at 13-15x the tokens, and produce about 7 more unsupported specifics per post.
2. **Grounding is the one intervention that worked.** Versus the otherwise-identical feedback pipeline, it cut unsupported claims by about 5.5 per post (95% CI [-7.0, -4.1]).
3. **Grounding has a price.** Judged quality fell by about 0.44 (CI [-0.73, -0.16]) and posts contained fewer specific claims.
4. **The feedback loop works but added nothing measurable.** It triggered in roughly a quarter of runs.
5. **Two methodology corrections are documented:** an unequal baseline prompt and a circular grounding metric were both found and fixed.
6. **The grounding result survives a stricter test.** Counting only claims that contain numbers, about 2 of 216 numbers in linear and feedback posts were independently supported, versus 60% of the grounded variant's numbers.

---

## Architecture

```mermaid
flowchart LR
    T[Topic] --> R[Grounded Researcher<br/>web search]
    R --> W[Writer]
    W --> E[Editor]
    E --> V{Reviewer}
    V -- rejected + issues --> W
    V -- approved or max rounds --> H{Human approval}
    H -- rejected + feedback --> W
    H -- approved --> O[Final post]
```

The human checkpoint uses LangGraph's `interrupt()` with a checkpointer: the run pauses, state is saved under a `thread_id`, and `Command(resume=...)` continues it. Human rejections are capped at 2 rounds.

```
topics.json -> runner -> [baseline | linear | feedback | grounded] -> raw results
raw results -> quality judge (blind) -----------------------------> report, paired analysis
raw results + independent evidence pool -> claim verifier --------> grounding report
```

Details: [ARCHITECTURE](docs/ARCHITECTURE.md). Reasoning behind each choice: [DESIGN_DECISIONS](docs/DESIGN_DECISIONS.md).

---

## Run it as a service

```bash
uvicorn app.api:app --reload      # then open http://127.0.0.1:8000/docs
```

| Endpoint | Purpose |
|---|---|
| `POST /posts` `{"topic": "..."}` | Generate a post, then pause awaiting approval |
| `GET /posts/{thread_id}` | Status (`awaiting_approval`, `approved`, `rejected`), post, sources, token usage |
| `POST /posts/{thread_id}/decision` `{"approved": false, "feedback": "shorter"}` | Approve, or reject with feedback and trigger a revision |
| `GET /health` | Liveness check |

**Example session** (topic: "changing job markets")

1. `POST /posts` runs the pipeline and pauses. Status is `awaiting_approval`, and the response includes the post, its source URLs and usage. In this run the Reviewer rejected the first draft once, so it took 7 LLM calls, about 14k tokens and about 42 s.
2. `POST /posts/{thread_id}/decision` with `{"approved": false, "feedback": "make the post in 15 lines"}` sends the feedback to the Writer, which revises, and the run pauses again (`human_rounds: 1`, cumulative usage 13 LLM calls and about 25k tokens).
3. `POST /posts/{thread_id}/decision` with `{"approved": true}` finishes the run with status `approved`.

![Create post: the pipeline pauses for approval](docs/images/api-create-post.png)
![Reject with feedback: the post is revised and pauses again](docs/images/api-reject-revise.png)

**Docker**

```bash
docker build -t content-pipeline .
docker run --env-file .env -p 8000:8000 content-pipeline
```

**CI:** GitHub Actions runs the tests and a Docker build on every push to `main` and every pull request.

---

## Project structure

```
content-pipeline/
├── app/
│   ├── api.py                      # FastAPI service
│   ├── llm.py, state.py            # Model factory, shared graph state
│   ├── tools/search.py             # Web search (never raises)
│   ├── agents/                     # base (retries, metrics), researcher, grounded_researcher,
│   │                               # writer, editor, fact_checker, reviewer
│   └── graphs/                     # baseline, linear, feedback, grounded, approval
├── evals/                          # runner, judge, evidence, grounding, reports, paired, numeric_claims
├── tests/                          # 8 tests, no API calls (fake agents)
├── docs/                           # Architecture, decisions, experiments, roadmap, results/
├── .github/workflows/ci.yml
├── Dockerfile, .dockerignore
├── main.py                         # Run all benchmark variants on one topic
└── CHANGELOG.md
```

---

## Quickstart

**Prerequisites:** Python 3.10+, a free [Groq](https://console.groq.com) API key. Web search uses `ddgs` and needs no key.

```bash
git clone https://github.com/procoder282/Multi-Agent-Content-Generation-Pipeline-.git
cd Multi-Agent-Content-Generation-Pipeline-
python -m venv venv
venv\Scripts\activate            # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
copy .env.example .env           # macOS/Linux: cp .env.example .env
```

Edit `.env`:

```
GROQ_API_KEY=gsk_your_real_key
MODEL_NAME=<a model available to your key>
JUDGE_MODEL_NAME=<optional: a different model for judging>
```

```bash
python -m pytest -q                                   # tests (no API calls)
python main.py "why competitive programming helps"    # one topic, all four variants
```

**Full benchmark** (resumable; free tiers are rate-limited, so expect it to take a while):

```bash
python -m evals.runner --repeats 1
python -m evals.judge
python -m evals.evidence
python -m evals.grounding
python -m evals.report && python -m evals.paired && python -m evals.grounding_report
```

---

## Known limitations

1. **Small sample:** 15 topics, one repeat. Small effects cannot be excluded.
2. **LLM judge and verifier** are blind and shuffled but not validated against human labels; the verifier sometimes counts generic statements as claims.
3. **Evidence is search snippets**, not full pages. "Unsupported" is not "false".
4. **Grounded posts are less specific and scored lower on engagement.**
5. **Service is a demo:** pending approvals live in memory (lost on restart), requests block while generating (30-90 s), and there is no authentication. A production version would use a persistent checkpointer, background jobs, and auth.
6. **One provider and model family.**

---

## Future work

Parallel multi-platform fan-out, model routing for cost, full-page retrieval, publishing through the official LinkedIn API behind the approval gate, tracing with LangSmith or Langfuse, judge validation against human labels.

---

## Documentation

| Document | Contents |
|---|---|
| [ARCHITECTURE](docs/ARCHITECTURE.md) | State, agents, graphs, routing, instrumentation, evaluation harness, API |
| [DESIGN_DECISIONS](docs/DESIGN_DECISIONS.md) | Why each choice was made, with alternatives |
| [EXPERIMENTS](docs/EXPERIMENTS.md) | Setup, results, findings, validity checks, limitations |
| [ROADMAP](docs/ROADMAP.md) | Phases, exit criteria, future work |
| [docs/results/](docs/results/) | Generated reports |
| [CHANGELOG](CHANGELOG.md) | Version history |

---

## Git workflow

`main` is always working and tagged (`v0.1-linear` ... `v1.0.0`). Work happens on `feat/*` branches merged by pull request, with conventional commit messages. Secrets live only in `.env` (gitignored); `.env.example` is the template.