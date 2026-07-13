# 🧬 OpenEvolve — Evolving Dijkstra Implementations

> An automated evolution playground that uses generation, execution, evaluation, and mutation to discover optimized implementations of Dijkstra's shortest-path algorithm.

<p align="left">
  <a href="LICENSE">
    <img src="https://img.shields.io/badge/License-MIT-blue.svg?style=flat-square" alt="License: MIT">
  </a>
  <a href="https://www.python.org/">
    <img src="https://img.shields.io/badge/python-3.11%2B-blue?style=flat-square&logo=python&logoColor=white" alt="Python: 3.11+">
  </a>
  <a href="https://github.com/subho004/openevolve-guide">
    <img src="https://img.shields.io/github/repo-size/subho004/openevolve-guide?style=flat-square" alt="Repository Size">
  </a>
  <a href="https://github.com/subho004/openevolve-guide/stargazers">
    <img src="https://img.shields.io/github/stars/subho004/openevolve-guide?style=flat-square&logo=github" alt="GitHub Stars">
  </a>
  <a href="https://github.com/subho004/openevolve-guide/issues">
    <img src="https://img.shields.io/github/issues/subho004/openevolve-guide?style=flat-square" alt="GitHub Issues">
  </a>
</p>

---

## 🔍 Overview

OpenEvolve is a research playground demonstrating an automated feedback loop where LLMs (or local heuristics) propose Python implementations of Dijkstra's shortest-path algorithm. Candidates are executed under isolated conditions, measured, and then evolved through selection and mutation to optimize execution speed and memory usage.

### 🗺️ Quick Links
* 🖥️ **Core Driver:** [main.py](file:///Users/subhajithait/Documents/testing/openevolve-test/main.py)
* 🏆 **Best Result:** [best_candidate.py](file:///Users/subhajithait/Documents/testing/openevolve-test/best_candidate.py)
* 📜 **Evolution Log:** [evolution_history.json](file:///Users/subhajithait/Documents/testing/openevolve-test/evolution_history.json)
* 🛠️ **Test Suite:** [open_evolve/test_cases.py](file:///Users/subhajithait/Documents/testing/openevolve-test/open_evolve/test_cases.py)
* 📦 **Dependencies:** [requirements.txt](file:///Users/subhajithait/Documents/testing/openevolve-test/requirements.txt)

---

## ⚡ Highlights

* 🛡️ **Safe Sandbox Execution:** Uses subprocess process-isolation and strict timeouts to prevent infinite loops and unsafe actions.
* 📊 **Multi-Objective Scoring:** Evaluates candidates based on both execution speed and peak memory consumption.
* 🧩 **AST Similarity Penalty:** Employs Abstract Syntax Tree (AST) similarity checks to penalize and disincentivize candidates that simply wrap existing libraries or cheat.
* 🤖 **Hybrid LLM & Heuristic Engine:** Leverages OpenAI's API for code generation and mutations, falling back automatically to local heuristics when offline or if keys are missing.

---

## 🏗️ Architecture

```mermaid
flowchart LR
  A[LLM Generator / Heuristics] --> B[Candidate Code]
  B --> C[Executor - Process & Timeout & Memory]
  C --> D[Evaluation - Correctness / Time / Memory]
  D --> E[Evolution Engine - Select / Mutate / Generate]
  E --> B
  
  style A fill:#f9f,stroke:#333,stroke-width:2px
  style C fill:#fffbcc,stroke:#333
```

---

## 🚀 Getting Started

### 📋 Prerequisites
- Python `3.11+`
- OpenAI API Key (optional, for LLM-based mutations)

### 🔧 Installation

1. Clone the repository and navigate to the directory:
   ```bash
   git clone https://github.com/subho004/openevolve-guide.git
   cd openevolve-guide
   ```

2. Set up a virtual environment and install dependencies:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

3. *(Optional)* Configure your environment variables for LLM usage:
   ```bash
   cp .env.sample .env
   # Add your OpenAI API key inside the .env file:
   # OPENAI_API_KEY=sk-...
   ```

### 🏃 Running the Evolution Loop

Run the main evolution driver:
```bash
python main.py
```

#### Outputs
- `best_candidate.py` — The current top-scoring implementation of Dijkstra's algorithm.
- `evolution_history.json` — Detailed JSON log containing per-generation scores and population history for post-evolution analysis.

---

## 📁 Modules Directory

| Module | Description |
| :--- | :--- |
| [`open_evolve/test_cases.py`](file:///Users/subhajithait/Documents/testing/openevolve-test/open_evolve/test_cases.py) | Random graph generator and benchmark test-case builder. |
| [`open_evolve/ground_truth.py`](file:///Users/subhajithait/Documents/testing/openevolve-test/open_evolve/ground_truth.py) | Reference implementation used for correctness verification. |
| [`open_evolve/llm_gen.py`](file:///Users/subhajithait/Documents/testing/openevolve-test/open_evolve/llm_gen.py) | OpenAI wrapper and heuristic/mutation fallback logic. |
| [`open_evolve/executor.py`](file:///Users/subhajithait/Documents/testing/openevolve-test/open_evolve/executor.py) | Sandbox executor measuring runtime and peak memory (via `tracemalloc`). |
| [`open_evolve/evaluator.py`](file:///Users/subhajithait/Documents/testing/openevolve-test/open_evolve/evaluator.py) | Correctness verification and multi-objective score calculations. |
| [`open_evolve/evolution.py`](file:///Users/subhajithait/Documents/testing/openevolve-test/open_evolve/evolution.py) | Main evolutionary loop, selection mechanics, and population management. |

---

## ⚙️ Customization & Tuning

* **Scale Benchmark Complexity:** Increase graph size or node/edge counts in `generate_test_cases()` inside [`main.py`](file:///Users/subhajithait/Documents/testing/openevolve-test/main.py) to make runtime metrics more pronounced.
* **Adjust AST Penalties:** Modify `SIMILARITY_PENALTY` in [`open_evolve/evaluator.py`](file:///Users/subhajithait/Documents/testing/openevolve-test/open_evolve/evaluator.py) to configure the tolerance level against wrapper code.
* **Optimize LLM Prompts:** Customize the generation prompts in [`open_evolve/llm_gen.py`](file:///Users/subhajithait/Documents/testing/openevolve-test/open_evolve/llm_gen.py) to ask for low-memory strategies or specific algorithmic variations.

---

## 🔮 Roadmap / Future Enhancements

- [ ] **Asymptotic Analysis:** Create a benchmark harness running candidates across multiple scaled graph sizes to fit a regression model for asymptotic behavior.
- [ ] **Visualization Notebook:** Build a Jupyter notebook to visualize performance trends and AST similarity variations from `evolution_history.json`.

---

## 📄 License & Safety Disclaimer

This project is licensed under the [MIT License](LICENSE) - see the [LICENSE](LICENSE) file for details.

> [!WARNING]
> This is an experimental research project. Because it executes automatically generated code, appropriate process isolation and time limits are implemented, but you should review candidate code in `best_candidate.py` before executing it outside the sandbox.
