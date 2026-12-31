# Random Tree Search for LLM Reasoning

**Can search over LLM-generated reasoning steps outperform a single chain of thought?**

This project compares **randomized** and **systematic** search strategies for solving reasoning tasks with a Large Language Model (LLM). Instead of asking the model for one answer, the system lets it propose several candidate next steps, organizes them as a **search tree**, and explores that tree with **Random Search**, **Breadth-First Search (BFS)**, or **Depth-First Search (DFS)**. The results are benchmarked against a **Direct LLM** baseline.

> **Status:** Under development — 5-day team project. Day 1 (setup and interface contracts) is complete: shared interfaces, module skeletons, initial datasets, tests, and the mock Streamlit UI are in place.

**Project docs:** [Architecture & data flow](docs/architecture.md) · [Interface contracts](docs/interface_contracts.md) · [Setup & verification](docs/setup.md) · [Contributing & review guide](docs/contributing.md)

---

## Table of Contents

1. [About the Project](#1-about-the-project)
2. [How It Works](#2-how-it-works)
3. [Search Methods](#3-search-methods)
4. [System Architecture](#4-system-architecture)
5. [Repository Structure](#5-repository-structure)
6. [Team & Module Ownership](#6-team--module-ownership)
7. [Evaluation](#7-evaluation)
8. [Getting Started](#8-getting-started)
9. [Usage](#9-usage)
10. [Development Workflow](#10-development-workflow)
11. [5-Day Timeline](#11-5-day-timeline)
12. [Course Requirement Mapping](#12-course-requirement-mapping)

---

## 1. About the Project

### The problem

An LLM answering a reasoning problem usually produces **one linear chain of thought**. If any single step is wrong, the final answer is wrong — and the model has no way to backtrack.

### The idea

Treat reasoning as a **tree search**:

- Each **node** is a partial solution (the problem plus the steps taken so far).
- Each **edge** is a candidate step proposed by the LLM.
- **Expanding** a node means asking the LLM for several candidate next steps (children).
- A **search algorithm** decides which node to expand next, and when to stop.

### Research question

> Does exploring multiple LLM-generated reasoning branches with random or systematic search improve accuracy over a direct LLM answer, and at what cost in time, nodes, and LLM calls?

### Scope

| Item | Detail |
|---|---|
| LLM backend | Local model via [Ollama](https://ollama.com/) |
| Tasks | Mathematics, logical reasoning, Game of 24 |
| Methods | Direct LLM, Random Search, BFS, DFS |
| Interface | Streamlit web application |

---

## 2. How It Works

### Reasoning loop

```
Problem
   │
   ▼
Root node ──► LLM generates k candidate steps ──► Child nodes
                                                        │
                          ┌─────────────────────────────┘
                          ▼
              Search algorithm selects next node
                          │
                          ▼
                 Evaluator checks answer
                          │
             ┌────────────┴────────────┐
             ▼                         ▼
        Solved → stop            Not solved → expand further
                                       (until depth / node / call budget is reached)
```

### Step by step

1. **Start** — the problem statement becomes the root of the tree.
2. **Generate** — the LLM receives the current node and its path, and proposes candidate next steps.
3. **Expand** — the tree module attaches the candidates as children of that node.
4. **Select** — the search algorithm chooses which node to expand next (randomly, level by level, or depth first).
5. **Validate** — the evaluator checks whether a node's path yields a valid final answer.
6. **Stop** — exploration ends when a solution is found or the budget (max depth, branching factor, max nodes, max LLM calls) is exhausted.

> The **search engine controls the loop**: it decides when the LLM generates children, when nodes are evaluated, and when exploration stops.

### Worked example — Game of 24

**Problem:** Use 2, 3, 4, and 5 to obtain 24.

```
                         [2, 3, 4, 5]
                    /         |         \
              (5 - 2)     (5 + 3)      (4 x 2)
               /  \          /  \         /  \
        ((5-2)+3)[x4]  ...  ...  ...   ...   ...
                 │
                 ▼
          ((5 - 2) + 3) x 4 = 24  ✓
```

A direct LLM must find this path in one attempt. Tree search can try several branches and backtrack when one fails.

---

## 3. Search Methods

All four methods run on the same problems, datasets, and budgets.

| Method | Type | Expansion order | Stops when | Sample uses one branch |
|---|---|---|---|---|
| **Direct LLM** | Baseline | No tree — one prompt, one answer | LLM responds | — |
| **Random Search** | Randomized | Randomly chosen frontier node | Solution found or budget exhausted | Exploratory, no guarantees |
| **BFS** | Systematic | Level by level (shallowest first) | First solution found | Finds the shallowest solution |
| **DFS** | Systematic | Deepest node first, then backtrack | First solution found | Follows one branch to the limit |

### Why compare them?

- **Random Search** trades guarantees for simplicity and diversity of exploration.
- **BFS** guarantees the shortest solution path but must expand many nodes first (more LLM calls).
- **DFS** uses fewer nodes on average but may get stuck in a bad branch or find a long, suboptimal path.
- **Direct LLM** shows what the model can do without search, isolating the benefit of tree search.

Each search records the **visit order**, **visited nodes**, and **solution path**, so the process can be visualized and compared.

---

## 4. System Architecture

| # | Component | Responsibility | Owner |
|---|---|---|---|
| 1 | **User Interface** (Streamlit) | Problem input, algorithm selection, tree visualization, solution display | Leng Vicheka |
| 2 | **LLM Integration** | Prompt templates, Ollama client, candidate generation, Direct LLM baseline | DOEUN BUNHENG |
| 3 | **Tree & Generation** | `TreeNode`, parent-child links, expansion, random tree generation, path reconstruction | Choub Botumraksa |
| 4 | **Search Engine** | Random Search, BFS, DFS, stopping conditions, budget and seed | Lun Rathana |
| 5 | **Evaluation** | Datasets, answer validation, metrics, repeated experiments | Thean |

### Data flow

```
[User Input] ──► [Streamlit App] ──► [Pipeline]
                                         │
              ┌──────────────────────────┼──────────────────────────┐
              ▼                          ▼                          ▼
      [LLM Integration]          [Search Engine]            [Tree Structure]
      (generate candidates)      (pick next node,           (store nodes,
              │                   stop, log visits)          expand, rebuild path)
              └──────────────────────────┼──────────────────────────┘
                                         ▼
                                [Evaluator & Metrics]
                                         │
                                         ▼
                               [Visualization / App]
```

`src/pipeline.py` orchestrates the loop. The search engine asks the tree for the next node, asks the LLM for candidates only when a node is expanded, asks the evaluator whether a node is a solution, and records metrics for every step.

---

## 5. Repository Structure

```
Random-Tree-Search-LLM/
│
├── app.py                          # Streamlit application (Module 05)
├── README.md
├── requirements.txt
├── pytest.ini
│
├── .github/
│   ├── pull_request_template.md
│   └── workflows/
│       └── tests.yml               # CI: pytest on Python 3.11 and 3.12
│
├── configs/
│   └── search_config.json          # Model, depth, branching factor, budget, seed
│
├── data/
│   ├── mathematics.json            # Module 04
│   ├── logical_reasoning.json
│   └── game_of_24.json
│
├── docs/
│   ├── architecture.md             # Components, data flow, error handling
│   ├── interface_contracts.md      # Frozen interfaces for all modules
│   ├── setup.md                    # Install, configure, verify
│   └── contributing.md             # Branch, commit, PR and review workflow
│
├── experiments/
│   ├── run_baseline.py             # Direct LLM baseline          (Module 01)
│   └── compare_methods.py          # All four methods compared    (Module 04)
│
├── notebooks/
│   ├── 01_tree_generation.ipynb    # Module 02
│   ├── 02_search_algorithms.ipynb  # Module 03
│   └── 04_evaluation.ipynb         # Module 04
│
├── src/
│   ├── config.py                   # SearchConfig + loader        (Module 01)
│   ├── llm_client.py               # Ollama connection            (Module 01)
│   ├── prompts.py                  # Prompt templates             (Module 01)
│   ├── pipeline.py                 # End-to-end orchestration     (Module 01)
│   ├── tree.py                     # TreeNode                     (Module 02)
│   ├── tree_generator.py           # Expansion & random trees     (Module 02)
│   ├── evaluator.py                # Answer validation            (Module 04)
│   ├── metrics.py                  # Accuracy, time, nodes, calls (Module 04)
│   ├── visualization.py            # Tree & results plots         (Module 05)
│   └── search/                     # Core search engine           (Module 03)
│       ├── __init__.py
│       ├── base.py                 # Search interface & SearchResult
│       ├── random_search.py
│       ├── bfs.py
│       └── dfs.py
│
├── scripts/
│   └── check_environment.py        # Verify Python, packages, config, Ollama (Module 01)
│
├── tests/
│   ├── test_config.py              # Module 01
│   ├── test_environment.py         # Module 01
│   ├── test_llm_client.py          # Module 01
│   ├── test_prompts.py             # Module 01
│   ├── test_pipeline.py            # Module 01
│   ├── test_tree.py                # Module 02
│   ├── test_search.py              # Module 03
│   ├── test_evaluator.py           # Module 04
│   └── test_visualization.py       # Module 05
│
├── assets/
│   └── images/
│
└── results/
    └── figures/                    # Generated charts and tables
```

---

## 6. Team & Module Ownership

| Member | Role | Module | Branch |
|---|---|---|---|
| **DOEUN BUNHENG** | Project Leader & LLM Engineer | 01 — LLM Integration | `feature/llm-integration` |
| **Choub Botumraksa** | Tree Structure Developer | 02 — Tree Generation | `feature/tree-generation` |
| **Lun Rathana** | Search Algorithm Engineer | 03 — Core Search Engine | `feature/search-algorithms` |
| **Thean** | Data & Evaluation Engineer | 04 — Experimental Analysis | `feature/evaluation` |
| **Leng Vicheka** | Application & Visualization Engineer | 05 — User Interface | `feature/visualization` |

### Module 01 — LLM Integration (`DOEUN BUNHENG`)

Configure Ollama, design candidate-generation prompts, implement LLM branch generation and the direct LLM baseline, integrate all modules, review pull requests.

**Files:** `src/llm_client.py`, `src/prompts.py`, `src/pipeline.py`, `experiments/run_baseline.py`, `configs/search_config.json`

**Deliverable:** an LLM component that generates multiple candidate solution steps from the current node and its path.

### Module 02 — Tree Generation (`Choub Botumraksa`)

Implement `TreeNode`, parent-child relationships, random tree generation, node expansion, and path reconstruction; test depth and branching factor.

**Files:** `src/tree.py`, `src/tree_generator.py`, `notebooks/01_tree_generation.ipynb`, `tests/test_tree.py`

**Deliverable:** a working tree with configurable depth, branching factor, and node states.

### Module 03 — Core Search Engine (`Lun Rathana`)

Research randomized search; implement Random Tree Search, BFS, and DFS; add stopping conditions, budget, random seed, and visit logging; test all algorithms.

**Files:** `src/search/`, `notebooks/02_search_algorithms.ipynb`, `tests/test_search.py`

**Deliverable:** three working search algorithms on the same tree interface, each producing a visit order.

### Module 04 — Experimental Analysis (`Thean`)

Prepare the three datasets, implement answer validation and metrics, compare all four methods, run repeated experiments, and analyze results and limitations.

**Files:** `data/*.json`, `src/evaluator.py`, `src/metrics.py`, `experiments/compare_methods.py`, `notebooks/04_evaluation.ipynb`, `tests/test_evaluator.py`

**Deliverable:** a scientific comparison of Direct LLM, Random Search, BFS, and DFS.

### Module 05 — User Interface (`Leng Vicheka`)

Build the Streamlit app: problem input, algorithm selection, depth/branching controls, tree visualization, visited-branch highlighting, solution display, results view, and the live demonstration.

**Files:** `app.py`, `src/visualization.py`, `assets/images/`, `results/figures/`, `tests/test_visualization.py`

**Deliverable:** an interactive app showing the tree, explored branches, and selected solution for Random, BFS, and DFS.

### How the modules fit together

```
Leng Vicheka  ──►  User input / Streamlit
DOEUN BUNHENG ──►  LLM candidate generation
Choub Botumraksa ─► Tree structure & node expansion
Lun Rathana   ──►  Search algorithm (Random / BFS / DFS)
        │
        └──► repeat generation and exploration within the search budget
                          │
Thean         ──►  Solution validation & evaluation
Leng Vicheka  ──►  Final answer & visualization
```

The **search engine** controls when the LLM generates children, when nodes are evaluated, and when exploration stops.

---

## 7. Evaluation

### Datasets

| File | Task | Answer type |
|---|---|---|
| `data/mathematics.json` | Arithmetic and word problems | Numeric / expression |
| `data/logical_reasoning.json` | Deduction and logic puzzles | Choice / short answer |
| `data/game_of_24.json` | Use four numbers and basic operations to make 24 | Arithmetic expression |

### Metrics

| Metric | Definition |
|---|---|
| **Accuracy** | Fraction of problems solved correctly |
| **Time** | Wall-clock seconds per problem |
| **Nodes** | Number of tree nodes generated and expanded |
| **LLM calls** | Number of model requests |

### Comparison table (to be completed by Day 4)

| Method | Accuracy | Time | Nodes | LLM calls |
|---|---|---|---|---|
| Direct LLM | TBD | TBD | — | TBD |
| Random Search | TBD | TBD | TBD | TBD |
| BFS | TBD | TBD | TBD | TBD |
| DFS | TBD | TBD | TBD | TBD |

### Planned user interface

```
LLM Tree Search
Problem input: Use 2, 3, 4 and 5 to obtain 24.
Search algorithm: Random | BFS | DFS
Max depth: 3
Branching factor: 3
Maximum possible nodes in a full tree: 40
Example solution: ((5 - 2) + 3) x 4 = 24
```

---

## 8. Getting Started

### Prerequisites

- Python 3.10+
- [Ollama](https://ollama.com/) running locally with a pulled model, e.g. `ollama pull qwen2.5:7b`

### Installation

```bash
git clone https://github.com/doeunbunheng/Random-Tree-Search-LLM.git
cd Random-Tree-Search-LLM
git checkout develop

python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
# source .venv/bin/activate

pip install -r requirements.txt
```

### Configuration

Edit `configs/search_config.json` to set the model name, max depth, branching factor, node budget, LLM-call budget, and random seed.

---

## 9. Usage

```bash
# 1. Direct LLM baseline
python experiments/run_baseline.py

# 2. Compare Random Search, BFS, and DFS
python experiments/compare_methods.py

# 3. Launch the interactive app
streamlit run app.py

# 4. Run the tests
pytest
```

---

## 10. Development Workflow

| Step | Rule |
|---|---|
| Branch | Work only on your assigned `feature/*` branch |
| Commits | Small, clear messages describing what changed |
| Pull request | Open a PR to `develop`; DOEUN BUNHENG reviews and merges |
| Integration | `develop` receives all merged modules; Day 3 is dedicated to integration |
| Release | `main` holds stable, released versions (tagged `v1.0` on Day 5) |
| Interface changes | Only through a PR to `develop`, with all members notified |

---

## 11. 5-Day Timeline

| Day | Theme | Milestone |
|---|---|---|
| **Day 1** | Setup & Interface Contracts | Architecture frozen, repo scaffolded, branches created, interfaces agreed |
| **Day 2** | Module Implementation | Every module works standalone and passes its unit tests |
| **Day 3** | Integration | One problem solved end-to-end through all four methods; live Streamlit app |
| **Day 4** | Experiments & Analysis | Repeated runs, complete comparison table, figures in `results/figures/` |
| **Day 5** | Finalization & Demo | All tests pass on `main`, tagged `v1.0`, report complete, demo rehearsed |

### Daily ownership

| Day | DOEUN BUNHENG | Choub Botumraksa | Lun Rathana | Thean | Leng Vicheka |
|---|---|---|---|---|---|
| **1** | Architecture, repo, config, Ollama check | `TreeNode` + tests skeleton | `BaseSearch` + Random skeleton | Datasets + evaluator skeleton | Streamlit page with mock data |
| **2** | Prompts, branch generation, Direct LLM baseline | Tree generation, expansion, path reconstruction | Random, BFS, DFS, budget, seed, tests | Validation, metrics, evaluator tests | Tree visualization, visited highlight, solution view |
| **3** | `pipeline.py`, merge branches to `develop` | Stable expansion under all searches | Algorithms on live LLM tree | Validator connected to pipeline | Live pipeline wired into app |
| **4** | Prompt/config tuning | Large-tree performance checks | Search correctness review | Experiments, results table, limitations | Figures + results view |
| **5** | Final reviews, release `v1.0`, README | Slides on tree structure | Slides on search algorithms | Final evaluation report | Demo script, live demo, backup video |

### Day gates

| Day | Gate |
|---|---|
| **1** | Interfaces pushed to `develop`; all feature branches created; each member has at least one commit |
| **2** | Every module runs against the Day-1 interfaces; all unit tests green |
| **3** | One Game of 24 problem runs end-to-end through Direct LLM, Random, BFS, and DFS |
| **4** | Filled comparison table and all figures saved |
| **5** | Live demo works, report complete, repository tagged and submitted |

### Risks & mitigations

| Risk | Mitigation | Owner |
|---|---|---|
| Ollama/LLM slow or unavailable during demo | Cache Day-4 results; backup recording; mock LLM option | DOEUN BUNHENG |
| Interface changes after Day 1 | Changes only via PR to `develop`, all notified | DOEUN BUNHENG |
| Integration slips into Day 4 | Feature freeze at end of Day 2; Day 3 is integration-only | All |
| Search budget runs out before a solution | Log stopping conditions clearly; report failures honestly | Lun Rathana |
| Dataset/validation disagreements | Validator contract agreed Day 1; Thean owns final decision | Thean |

---

## 12. Course Requirement Mapping

| Required activity | Responsible member |
|---|---|
| 1. Study tree structures and randomized search | Choub Botumraksa + Lun Rathana |
| 2. Implement random tree generation using Python | Choub Botumraksa |
| 3. Explore different branches and possible solutions | Lun Rathana |
| 4. Connect search with an LLM | DOEUN BUNHENG |
| 5. Test mathematics and logical reasoning tasks | Thean |
| 6. Compare randomized and systematic search | Thean + Lun Rathana |
| Final system and demonstration | All members + Leng Vicheka |
