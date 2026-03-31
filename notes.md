# OpenEvolve Notes — Research Summary

Version: draft

## Overview

These notes summarize the OpenEvolve project: goals, architecture, experimental findings, and suggested next steps for research and evaluation. This is a companion to `PAPER.md` and `README.md` and is formatted for quick reading and iterative updates.

## Abstract

OpenEvolve explores iterative improvement of algorithm implementations using LLMs and evolutionary techniques. The pipeline is: generate candidate code → execute safely → evaluate against ground truth and performance metrics → mutate/select → repeat. We measure runtime, peak memory, and penalize trivial wrappers via AST similarity.

## System Architecture (flow)

```mermaid
flowchart LR
  G[Generator - LLM / heuristics] --> C[Candidate code]
  C --> X[Executor - process, timeout, tracemalloc]
  X --> V[Evaluator - correctness / time / memory]
  V --> E[Evolution Engine - select / mutate]
  E --> C
  style G fill:#e6f7ff,stroke:#333
  style X fill:#fff2cc,stroke:#333
```

## Evolution Loop Sequence

```mermaid
sequenceDiagram
  participant L as LLM/Heuristic
  participant E as Evaluator
  participant P as Population
  participant S as Selector

  L->>P: Generate candidates
  P->>E: Execute & Evaluate
  E-->>S: Scores
  S->>P: Keep top-K, mutate, expand
  Note right of P: repeat for N generations
```

## Additional Illustrations

Component dependency:

```mermaid
graph TD
  subgraph Core
    A[Generator]
    B[Executor]
    C[Evaluator]
    D[Evolution]
  end
  subgraph Utils
    G[Logging]
    H[Test-case gen]
    I[Ground truth]
  end
  A --> B
  B --> C
  C --> D
  H --> A
  I --> C
  G --> A
  G --> B
  G --> C
```

Scoring formula (visual):

```mermaid
flowchart LR
  T[Time score] --> S[Composite score]
  M[Memory score] --> S
  P[Similarity penalty] --> S
  S --> R[Rank / Selection]
```

Example candidate snippet (illustrative):

```python
def dijkstra(graph, source):
    import heapq
    n = len(graph)
    dist = [float('inf')] * n
    dist[source] = 0.0
    pq = [(0.0, source)]
    while pq:
        d,u = heapq.heappop(pq)
        if d != dist[u]:
            continue
        for v,w in graph[u]:
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                heapq.heappush(pq, (nd, v))
    return {i: dist[i] for i in range(n)}
```

## Key Components

- `open_evolve/llm_gen.py`: Handles generation. Tries LLM calls (supports new/old clients), falls back to handcrafted variants and mutations, and logs which path was used.
- `open_evolve/executor.py`: Runs code in isolated processes, captures runtime and peak memory with `tracemalloc`, enforces timeouts.
- `open_evolve/evaluator.py`: Verifies correctness against ground truth, aggregates runtime/memory, computes an AST-based similarity penalty.
- `open_evolve/evolution.py`: Initializes a diverse population, evaluates in parallel using threads (processes for safety), applies elitism and mutation.

## Experimental Findings (so far)

- LLM integration initially failed due to `openai` SDK API changes (ChatCompletion removed). After updating `llm_gen` to try the modern interface and robust extraction, the system successfully generated LLM candidates (logs show HTTP 200 responses).
- Many LLM outputs still implement Dijkstra with micro-optimizations; measurable runtime differences are small on the default testbed. Peak memory tends to track input size rather than code micro-optimizations.
- AST similarity penalty effectively discourages trivial wrappers, but may over-penalize minor refactorings; consider a softened penalty for stylistic differences.

## Recommendations to Increase Differentiation

1. Multi-scale benchmarking: evaluate candidates on a range of graph sizes (e.g., N, 2N, 4N) and compute a growth-rate score (fit runtime vs N).
2. Increase diversity: expand mutation operators to introduce algorithmic variations (e.g., alternate priority queue implementations, early-exit heuristics, bidirectional searches where applicable).
3. Prompt engineering: ask LLM to produce alternative algorithmic strategies (e.g., memory-constrained variant, optimized for dense graphs, or using adjacency matrix representations) to encourage structural changes.
4. Relax AST penalty: switch to a two-stage similarity: (a) light AST match for broad structure, (b) token-level similarity for stylistic matches; only apply heavy penalty when ASTs are nearly identical.

## Suggested Experiments (reproducible setups)

- Lightweight: 24 test cases, node sizes 10–80, generations=10, population=7 (current default).
- Differentiation: 100 test cases, include sizes 50, 200, 800; generations=20, population=12; timeouts increased (e.g., 10s per case) and run on a machine with more cores.

## Evaluation Metrics

- Correctness (required): boolean per test-case.
- Total runtime: sum of runtimes across test cases.
- Peak memory: aggregate peak bytes across runs.
- Structural novelty: AST similarity score vs baseline.
- Composite score: weighted sum (configurable in `evaluator.py`). Consider reporting Pareto front for time vs memory.

## Reproducibility Checklist

- Save `best_candidate.py` and `evolution_history.json` for each run.
- Log LLM usage and raw responses to `logs/` when available (consider privacy and cost).
- Save the random seed used for test-case generation.

## Future Notes / Ideas

- Integrate container-based sandboxing for stronger isolation.
- Add automated validation harness for each saved candidate (run on a held-out dataset).
- Implement a leaderboard and visualize progress across runs (notebook + plots).

## Commands

```bash
# create venv
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# run default experiment
python main.py

# inspect results
cat evolution_history.json | jq '.'
```

## References & Links

- See `README.md` and `PAPER.md` for fuller background and context.
- Code files: `open_evolve/*`.

---

Notes written by OpenEvolve automation (draft). Update with experimental results and citations as needed.
