# Multi-Agent Content Pipeline

An orchestration-first multi-agent system that turns a one-line idea into a LinkedIn post, built with **LangGraph**. It is designed as a controlled experiment: the same task is solved by three architectures, and each is measured on cost, latency, and output quality.

| Variant | Architecture | Purpose |
|---|---|---|
| **Baseline** | One prompt, one LLM call (same format constraints as the Writer) | Control group |
| **Linear pipeline** | Researcher → Writer → Editor → Fact-Checker | Measures the value of role specialization |
| **Feedback pipeline** | Researcher → Writer → Editor → Reviewer, with a rejection loop back to the Writer | Measures the value of non-linear control flow |

> **Status:** Phases 0-3 complete (baseline, linear, feedback loop, benchmark). Next: Phase 4, grounding. See [ROADMAP](docs/ROADMAP.md).

---

## Headline results (Phase 3 benchmark)

15 topics, 3 variants, blind LLM judge. Full tables, paired analysis, and caveats are in [EXPERIMENTS](docs/EXPERIMENTS.md).

| Variant | Quality (1-5) | Unverified claims / post | Tokens | Latency (s) |
|---|---|---|---|---|
| Baseline | 4.02 ± 0.34 | 1.1 | ~619 | 1.3 |
| Linear | 3.87 ± 0.30 | 8.2 | ~7,800 | 12.6 |
| Feedback | 3.87 ± 0.39 | 8.1 | ~9,300 | 14.2 |

- **No detectable quality gain.** Paired difference versus baseline is -0.16 (95% CI [-0.36, +0.04]). This is a null result, not proof the baseline is better.
- **13-15x the tokens and 10-11x the latency** for that outcome.
- **About 7 more specific, unverifiable claims per post**, higher on all 15 topics. These are counted, not fact-checked.
- **The feedback loop works but adds nothing measurable.** It triggered in 27% of runs; quality matches the linear pipeline.
- **A methodology correction is documented.** The first benchmark pass used an unequal baseline prompt and made the pipelines look better; it was fixed and re-run.

**Takeaway:** adding agents did not help. Grounding is the problem, which is why Phase 4 adds retrieval-based verification.

---

## Why this project exists

Most multi-agent demos chain a few prompts and stop. This project asks the harder engineering question:

> **Does adding agents and control flow improve output enough to justify the extra tokens and latency?**

Answering it needed a fair baseline, instrumentation on every call, and a repeatable evaluation.

---

## Architecture at a glance

**Linear pipeline**

```mermaid
flowchart LR
    T[Topic] --> R[Researcher]
    R --> W[Writer]
    W --> E[Editor]
    E --> F[Fact-Checker]
    F --> O[Final post]
```

**Feedback pipeline**

```mermaid
flowchart LR
    T[Topic] --> R[Researcher]
    R --> W[Writer]
    W --> E[Editor]
    E --> V{Reviewer}
    V -- approved or max rounds --> O[Final post]
    V -- rejected + issues --> W
```

All agents read from and write to one shared state. A conditional edge after the Reviewer decides whether to finish or loop, capped at 3 rounds. See [ARCHITECTURE](docs/ARCHITECTURE.md).

**Evaluation harness**

```
topics.json -> runner -> [baseline | linear | feedback] -> raw results
raw results -> blind, shuffled judge -> judged results -> report + paired analysis
```

---

## Project structure

```
content-pipeline/
├── app/
│   ├── llm.py                 # LLM client factory (provider/model from .env)
│   ├── state.py               # Shared graph state schema
│   ├── agents/
│   │   ├── base.py            # call_llm(): retries, latency/token capture
│   │   ├── researcher.py
│   │   ├── writer.py          # Drafts; handles reviewer feedback
│   │   ├── editor.py
│   │   ├── fact_checker.py    # Linear graph's final agent
│   │   └── reviewer.py        # JSON approve/reject verdict
│   └── graphs/
│       ├── baseline.py        # Single-prompt control
│       ├── linear.py
│       └── feedback.py        # Conditional edge + revision loop
├── evals/
│   ├── topics.json            # Fixed topic set
│   ├── runner.py              # Resumable benchmark runner
│   ├── judge.py               # Blind LLM judge + code checks
│   ├── report.py              # Aggregate tables
│   ├── paired.py              # Paired comparison with bootstrap CIs
│   └── drop_variant.py        # Remove a variant's results before a re-run
├── tests/                     # Forced-rejection tests for the loop
├── docs/                      # Architecture, decisions, experiments, roadmap, results
├── main.py                    # Runs all variants on one topic
├── requirements.txt
├── .env.example
└── CHANGELOG.md
```

---

## Quickstart

**Prerequisites:** Python 3.10+, a free [Groq](https://console.groq.com) API key.

```bash
git clone https://github.com/procoder282/Multi-Agent-Content-Generation-Pipeline-.git
cd Multi-Agent-Content-Generation-Pipeline-

python -m venv venv
venv\Scripts\activate            # Windows
# source venv/bin/activate       # macOS / Linux

pip install -r requirements.txt
copy .env.example .env           # macOS/Linux: cp .env.example .env
```

Edit `.env`:

```
GROQ_API_KEY=gsk_your_real_key
MODEL_NAME=<a model available to your key>
JUDGE_MODEL_NAME=<optional: a different model for judging>
```

List models available to your key:

```bash
python -c "from dotenv import load_dotenv; load_dotenv(); from groq import Groq; print('\n'.join(sorted(m.id for m in Groq().models.list().data)))"
```

**Run one topic through all variants**
```bash
python main.py "why competitive programming helps in interviews"
```

**Run the benchmark** (resumable; free tiers may take a while because of rate limits)
```bash
python -m evals.runner --repeats 1
python -m evals.judge
python -m evals.report
python -m evals.paired
```

**Run tests**
```bash
python -m pytest -q
```

---

## Known limitations

1. **No external knowledge source.** Facts come from model memory, so statistics and named sources may be wrong.
2. **Self-verification bias.** The Reviewer checks the post against notes from the same model; it verifies consistency, not truth.
3. **Small sample.** 15 topics, one repeat. Small effects cannot be excluded.
4. **LLM judge.** Blind and shuffled, but not yet validated against human scores.
5. **Single provider and model family.**

---

## Roadmap

| Phase | Scope | Status |
|---|---|---|
| 0 | Scaffold, environment, Git hygiene | ✅ Done |
| 1 | Baseline + linear pipeline, per-call metrics | ✅ Done |
| 2 | Reviewer verdict + feedback loop | ✅ Done |
| 3 | Benchmark: blind judge, paired analysis, report | ✅ Done |
| 4 | Retrieval-based fact checking, parallel fan-out, human approval | ⏳ Next |
| 5 | Packaging, demo, final write-up | ⏳ Planned |

---

## Documentation

| Document | Contents |
|---|---|
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | State schema, agents, graphs, routing, instrumentation |
| [docs/DESIGN_DECISIONS.md](docs/DESIGN_DECISIONS.md) | Why each technical choice was made |
| [docs/EXPERIMENTS.md](docs/EXPERIMENTS.md) | Benchmark setup, results, findings, limitations |
| [docs/ROADMAP.md](docs/ROADMAP.md) | Phase plan and exit criteria |
| [docs/results/](docs/results/) | Generated benchmark reports |
| [CHANGELOG.md](CHANGELOG.md) | Version history |

---

## Git workflow

- `main` always holds a working, tagged state (`v0.1-linear`, `v0.2-feedback-loop`, `v0.3-evals`, ...).
- New work happens on `feat/<name>` branches and merges into `main` through pull requests.
- Conventional commit messages: `feat:`, `fix:`, `docs:`, `test:`, `chore:`.
- Secrets live only in `.env` (gitignored); `.env.example` documents required variables.