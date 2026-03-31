# OpenEvolve — Evolving Dijkstra Implementations

OpenEvolve is a small research playground that uses generation, execution, evaluation, and mutation to evolve Python implementations of Dijkstra's shortest-path algorithm. The project demonstrates an automated loop where LLMs (optional) propose code, candidates are executed and measured, then mutated and re-scored.

**Quick Links**

- Code: [main.py](main.py)
- Requirements: [requirements.txt](requirements.txt)
- Best result: [best_candidate.py](best_candidate.py)
- History: [evolution_history.json](evolution_history.json)
- Module: [open_evolve/test_cases.py](open_evolve/test_cases.py)

**Highlights**

- Safe execution using subprocess/process isolation and timeouts.
- Multi-objective scoring (runtime + memory) with an AST similarity penalty to disincentivize trivial wrappers.
- Optional LLM integration (OpenAI); falls back to local heuristics when no key or SDK mismatch.

**Architecture**

```mermaid
flowchart LR
  A[LLM Generator / heuristics] --> B[Candidate Code]
  B --> C[Executor - process & timeout & memory]
  C --> D[Evaluation - correctness / time / memory]
  D --> E[Evolution Engine - select / mutate / generate]
  E --> B
  style A fill:#f9f,stroke:#333,stroke-width:2px
  style C fill:#fffbcc,stroke:#333
```

**Setup**

1. Create and activate a virtualenv (recommended):

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. (Optional) Add an OpenAI key to `.env` (or your env):

```text
OPENAI_API_KEY=sk-...
```

**Run**

Run the evolution driver:

```bash
python main.py
```

Outputs

- `best_candidate.py` — the current top-scoring implementation.
- `evolution_history.json` — per-generation scored population (JSON) for analysis.

**Modules Overview**

- `open_evolve/test_cases.py` — random graph generator and test-case builder.
- `open_evolve/ground_truth.py` — reference Dijkstra implementation used for correctness checks.
- `open_evolve/llm_gen.py` — LLM integration + heuristic/mutation fallbacks. Loads `.env` and logs when LLM isn't used.
- `open_evolve/executor.py` — runs candidate code in a separate process, measures runtime and peak memory using `tracemalloc`.
- `open_evolve/evaluator.py` — correctness checks + multi-objective scoring (time, memory, AST similarity penalty).
- `open_evolve/evolution.py` — population initialization, parallel evaluation loop, mutation and selection.

**Tips to Increase Differentiation**

- Increase `count` and graph sizes in `generate_test_cases()` inside `main.py` to amplify runtime differences.
- Tune `SIMILARITY_PENALTY` in `open_evolve/evaluator.py` to relax or strengthen the penalty against wrappers.
- Improve the LLM prompt in `open_evolve/llm_gen.py` to ask explicitly for alternate algorithms or low-memory variants.

**Mermaid Diagram**

- The README contains an embedded flowchart above (Mermaid). Use a Markdown viewer that supports Mermaid to visualize it.

**License & Notes**

- This is an experimental project intended for research and demo purposes. Use caution when executing generated code; the system uses process isolation and timeouts but review outputs before trusting them.

If you want, I can:

- Add a benchmark harness that runs candidates across multiple scaled graph sizes and fits a regression for asymptotic behavior.
- Create a short notebook that visualizes `evolution_history.json` performance trends.
