# Multi-Agent Content Pipeline

An orchestration-first multi-agent system that turns a one-line idea into a publish-ready LinkedIn post, built with **LangGraph**. The project is designed as a controlled experiment: the same task is solved by three architectures of increasing complexity, and each is measured on cost, latency, and (from Phase 3) output quality.

| Variant | Architecture | Purpose |
|---|---|---|
| **Baseline** | One prompt, one LLM call | Control group |
| **Linear pipeline** | Researcher → Writer → Editor → Fact-Checker | Measures the value of role specialization |
| **Feedback pipeline** | Researcher → Writer → Editor → Reviewer, with a rejection loop back to the Writer | Measures the value of non-linear control flow |

> **Status:** Phases 0-2 complete (baseline, linear pipeline, feedback loop). Phase 3 (LLM-judge benchmark) in progress. See [ROADMAP](docs/ROADMAP.md).

---

## Why this project exists

Most "multi-agent" demos chain a few prompts together and stop. This project asks the harder engineering question:

> **Does adding agents and control flow actually improve output enough to justify the extra tokens and latency?**

Answering that requires a baseline, instrumentation on every call, and a repeatable evaluation. Those are the parts this repository focuses on, alongside the orchestration itself.

---

## Architecture at a glance

**Linear pipeline (Phase 1)**

```mermaid
flowchart LR
    T[Topic] --> R[Researcher]
    R --> W[Writer]
    W --> E[Editor]
    E --> F[Fact-Checker]
    F --> O[Final post]
```

**Feedback pipeline (Phase 2)**

```mermaid
flowchart LR
    T[Topic] --> R[Researcher]
    R --> W[Writer]
    W --> E[Editor]
    E --> V{Reviewer}
    V -- approved or max rounds --> O[Final post]
    V -- rejected + issues --> W
```

All agents read from and write to a single shared state object. A conditional edge after the Reviewer decides whether to finish or loop, with a hard cap of 3 review rounds. Full details are in [ARCHITECTURE](docs/ARCHITECTURE.md).

---

## Project structure

```
content-pipeline/
├── app/
│   ├── llm.py                 # LLM client factory (provider/model from .env)
│   ├── state.py               # Shared graph state schema
│   ├── agents/
│   │   ├── base.py            # call_llm(): LLM call + latency/token capture
│   │   ├── researcher.py      # Produces fact bullets for a topic
│   │   ├── writer.py          # Drafts post; handles reviewer feedback
│   │   ├── editor.py          # Tightens tone and clarity
│   │   ├── fact_checker.py    # Phase 1 final-pass agent (linear graph)
│   │   └── reviewer.py        # Phase 2 gatekeeper: JSON approve/reject verdict
│   └── graphs/
│       ├── baseline.py        # Single-prompt control
│       ├── linear.py          # Fixed-order LangGraph
│       └── feedback.py        # Conditional-edge LangGraph with revision loop
├── docs/                      # Architecture, design decisions, experiments, roadmap
├── evals/                     # Phase 3: judge + benchmark runner
├── tests/
├── outputs/                   # Generated runs and metrics (gitignored)
├── main.py                    # Runs all variants on one topic and prints metrics
├── requirements.txt
├── .env.example
└── CHANGELOG.md
```

---

## Quickstart

**Prerequisites:** Python 3.10+, a free [Groq](https://console.groq.com) API key.

```bash
git clone https://github.com/procoder282/content-pipeline.git
cd content-pipeline

python -m venv venv
venv\Scripts\activate            # Windows
# source venv/bin/activate       # macOS / Linux

pip install -r requirements.txt
```

Create your local config (never commit the real `.env`):

```bash
copy .env.example .env           # Windows   (macOS/Linux: cp .env.example .env)
```

Edit `.env`:

```
GROQ_API_KEY=gsk_your_real_key
MODEL_NAME=<a model available to your key>
```

Model availability on free tiers changes. List what your key can use:

```bash
python -c "from dotenv import load_dotenv; load_dotenv(); from groq import Groq; print('\n'.join(sorted(m.id for m in Groq().models.list().data)))"
```

Run all three variants on a topic:

```bash
python main.py "why competitive programming helps in interviews"
```

The script prints each variant's output and a metrics summary, and saves it to `outputs/last_run.json`.

---

## Early observations

Single-run, non-benchmark observations (n = 1 per topic; see [EXPERIMENTS](docs/EXPERIMENTS.md) for details and caveats):

- Multi-agent variants consumed roughly **14-21x** the tokens of the single-prompt baseline.
- Wall-clock latency was roughly **9-12x** higher for the linear pipeline and **30x+** for the feedback pipeline in these runs (the feedback figure is under investigation).
- The Reviewer approved on the first round in every run so far, so the rejection loop has not yet been exercised organically.
- **Factual grounding is the main open problem.** Agents with no external tools can produce fluent posts with specific, unverifiable statistics, and a same-model reviewer comparing against the same model's notes will not catch them. This is documented as a measured failure mode, with a planned fix in Phase 4.

Quality has not been measured yet. Phase 3 adds that.

---

## Known limitations

1. **No external knowledge source.** The Researcher relies on model memory, so statistics and named sources may be wrong.
2. **Self-verification bias.** The Reviewer checks the post against notes produced by the same model family; it verifies consistency, not truth.
3. **Small sample.** Current numbers come from individual runs and are not statistically meaningful.
4. **No retry/backoff.** Free-tier rate limits can inflate latency and may fail a run.

---

## Roadmap

| Phase | Scope | Status |
|---|---|---|
| 0 | Scaffold, environment, Git hygiene | ✅ Done |
| 1 | Baseline + linear 4-agent pipeline, per-call metrics | ✅ Done |
| 2 | Reviewer verdict + conditional feedback loop | ✅ Done |
| 3 | LLM-as-judge benchmark across all variants | 🔄 In progress |
| 4 | Web-search fact-checking, parallel fan-out, human approval, optional LinkedIn posting | ⏳ Planned |
| 5 | Packaging, demo, final write-up | ⏳ Planned |

Details and exit criteria: [ROADMAP](docs/ROADMAP.md).

---

## Documentation index

| Document | Contents |
|---|---|
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | State schema, agents, graphs, routing, instrumentation |
| [docs/DESIGN_DECISIONS.md](docs/DESIGN_DECISIONS.md) | Why each technical choice was made, with alternatives considered |
| [docs/EXPERIMENTS.md](docs/EXPERIMENTS.md) | Observed results, findings, and the Phase 3 evaluation design |
| [docs/ROADMAP.md](docs/ROADMAP.md) | Phase plan and exit criteria |
| [CHANGELOG.md](CHANGELOG.md) | Version history |

---

## Git workflow

- `main` always holds a working, tagged state (`v0.1-linear`, `v0.2-feedback-loop`, ...).
- New work happens on `feat/<name>` branches and merges into `main` when it runs end to end.
- Commit messages follow a conventional style: `feat:`, `fix:`, `docs:`, `chore:`.
- Secrets live only in `.env`, which is gitignored; `.env.example` documents required variables.