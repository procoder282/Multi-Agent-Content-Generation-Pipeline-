# Multi-Agent Content Pipeline

An orchestration-first multi-agent system that turns a one-line idea into a LinkedIn post, built with **LangGraph**. It is a controlled experiment: the same task is solved by four architectures, each measured on cost, latency, quality, and factual grounding.

| Variant | Architecture | Purpose |
|---|---|---|
| **Baseline** | One prompt (same format rules as the Writer) | Control group |
| **Linear** | Researcher → Writer → Editor → Fact-Checker | Value of role specialization |
| **Feedback** | Researcher → Writer → Editor → Reviewer, rejection loops back to the Writer (max 3 rounds) | Value of non-linear control flow |
| **Grounded** | Feedback pipeline with a web-search Researcher that writes only from retrieved snippets | Value of retrieval |

> **Status:** Phases 0-4c complete. Next: human-approval checkpoint, then packaging (v1.0). See [ROADMAP](docs/ROADMAP.md).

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
3. **Grounding has a price.** Judged quality fell by about 0.44 (CI [-0.73, -0.16]) and posts contained fewer specific claims. It trades engagement and specificity for verifiability.
4. **The feedback loop works but added nothing measurable.** It triggered in roughly a quarter of runs.
5. **Two methodology corrections are documented:** an unequal baseline prompt and a circular grounding metric were both found and fixed.
6. **The grounding result survives a stricter test.** Counting only claims that contain numbers, about 2 of 216 numbers in linear and feedback posts were independently supported, versus 60% of the grounded variant's numbers.

---

## Why this project exists

> Does adding agents and control flow improve output enough to justify the extra cost?

Answering that needed a fair baseline, instrumentation on every call, and an evaluation that checks facts, not only style.

---

## Architecture

```mermaid
flowchart LR
    T[Topic] --> R[Researcher]
    R --> W[Writer]
    W --> E[Editor]
    E --> V{Reviewer}
    V -- approved or max rounds --> O[Final post]
    V -- rejected + issues --> W
```

The **Grounded** variant swaps the Researcher for one that runs web searches and writes notes only from retrieved snippets. Nothing else changes, so any difference is attributable to retrieval.

```
topics.json -> runner -> [baseline | linear | feedback | grounded] -> raw results
raw results -> quality judge (blind) ------------------------------> report, paired analysis
raw results + independent evidence pool -> claim verifier ----------> grounding report
```

Details: [ARCHITECTURE](docs/ARCHITECTURE.md). Reasoning behind each choice: [DESIGN_DECISIONS](docs/DESIGN_DECISIONS.md).

---

## Project structure

```
content-pipeline/
├── app/
│   ├── llm.py                      # Model factory (from .env)
│   ├── state.py                    # Shared graph state
│   ├── tools/search.py             # Web search (never raises)
│   ├── agents/                     # base (retries, metrics), researcher, grounded_researcher,
│   │                               # writer, editor, fact_checker, reviewer
│   └── graphs/                     # baseline, linear, feedback, grounded
├── evals/                          # runner, judge, evidence, grounding, reports, paired, numeric_claims
├── tests/                          # Loop routing and grounded researcher tests (no API calls)
├── docs/                           # Architecture, decisions, experiments, roadmap, results/
├── main.py                         # Run all variants on one topic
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
python main.py "why competitive programming helps in interviews"   # one topic, all variants
python -m pytest -q                                                 # tests (no API calls)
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
2. **LLM judge and verifier** are blind and shuffled but not yet validated against human labels; the verifier sometimes counts generic statements as claims.
3. **Evidence is search snippets**, not full pages. "Unsupported" is not "false".
4. **One provider and model family.**
5. **Grounded posts are less specific and scored lower on engagement.**

---

## Roadmap

| Phase | Scope | Status |
|---|---|---|
| 0-2 | Scaffold, baseline, linear pipeline, feedback loop | ✅ |
| 3 | Benchmark: blind judge, paired analysis | ✅ |
| 4a-c | Grounded pipeline, independent evidence, claim verifier | ✅ |
| 4d | Human-approval checkpoint | ⏳ Next |
| 5 | FastAPI, Docker, CI, final write-up | ⏳ |

---

## Documentation

| Document | Contents |
|---|---|
| [ARCHITECTURE](docs/ARCHITECTURE.md) | State, agents, graphs, routing, instrumentation, evaluation harness |
| [DESIGN_DECISIONS](docs/DESIGN_DECISIONS.md) | Why each choice was made, with alternatives |
| [EXPERIMENTS](docs/EXPERIMENTS.md) | Setup, results, findings, validity checks, limitations |
| [ROADMAP](docs/ROADMAP.md) | Phases, exit criteria, future work |
| [docs/results/](docs/results/) | Generated reports |
| [CHANGELOG](CHANGELOG.md) | Version history |

---

## Git workflow

`main` is always working and tagged (`v0.1-linear` ... `v0.4-grounding`). Work happens on `feat/*` branches merged by pull request, with conventional commit messages. Secrets live only in `.env` (gitignored); `.env.example` is the template.