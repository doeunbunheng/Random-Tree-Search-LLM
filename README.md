# Random Tree Search for LLM Reasoning

A comparative study of randomized and systematic search strategies for LLM-based reasoning. Instead of relying on a single chain of thought, the system lets a Large Language Model generate candidate solution steps as branches of a search tree, then explores that tree with **Random Search**, **Breadth-First Search (BFS)**, or **Depth-First Search (DFS)**, and compares the results against a **Direct LLM** baseline.

> Status: Project under development (5-day build). This README describes the planned architecture, team responsibilities, and how to run the system once modules are integrated.

---

## Table of Contents

- [Overview](#overview)
- [Team & Responsibilities](#team--responsibilities)
- [System Architecture](#system-architecture)
- [Project Structure](#project-structure)
- [Modules](#modules)
- [Methods Compared](#methods-compared)
- [Datasets](#datasets)
- [Evaluation Metrics](#evaluation-metrics)
- [Setup](#setup)
- [Usage](#usage)
- [Development Workflow](#development-workflow)
- [5-Day Timeline](#5-day-timeline)
- [Mapping to Course Requirements](#mapping-to-course-requirements)

---

## Overview

Large Language Models often solve reasoning tasks with a single linear chain of thought. When that chain makes a wrong step, the whole answer fails. This project investigates whether **search over LLM-generated reasoning steps** improves accuracy on tasks such as arithmetic, logical reasoning, and the Game of 24.

The system works as follows:

1. A problem is given to the LLM at the root of a tree.
2. The LLM generates several candidate next steps (branches) for a node.
3. A search algorithm decides which node to expand next and when to stop.
4. Each candidate answer is validated by a rule-based evaluator.
5. The four methods — Direct LLM, Random Search, BFS, and DFS — are compared on accuracy, time, nodes generated, and LLM calls.

The **search engine controls the loop**: it decides when the LLM generates children, when nodes are evaluated, and when exploration stops within the configured budget.

---

## Team & Responsibilities

| Member | Role | Module | Branch |
|---|---|---|---|
| **DOEUN BUNHENG** | Project Leader & LLM Engineer | 01 — LLM Integration | `feature/llm-integration` |
| **Choub Botumraksa** | Tree Structure Developer | 02 — Tree Generation | `feature/tree-generation` |
| **Lun Rathana** | Search Algorithm Engineer | 03 — Core Search Engine | `feature/search-algorithms` |
| **Thean** | Data & Evaluation Engineer | 04 — Experimental Analysis | `feature/evaluation` |
| **Leng Vicheka** | Application & Visualization Engineer | 05 — User Interface | `feature/visualization` |

---

## System Architecture

```
                [ User Input / Streamlit UI ]  (Member 5 — Leng Vicheka)
                              |
                              v
               [ LLM Candidate Generation ]    (Member 1 — DOEUN BUNHENG)
                              |
                              v
              [ Tree Structure & Node Expansion ] (Member 2 — Choub Botumraksa)
                              |
                              v
       +----------------------+----------------------+
       |                      |                      |
 [ Random Search ]        [ BFS ]                [ DFS ]   (Member 3 — Lun Rathana)
       |                      |                      |
       +----------------------+----------------------+
                              |
                (repeat generation & exploration
                  within the search budget)
                              |
                              v
            [ Solution Validation & Evaluation ]  (Member 4 — Thean)
                              |
                              v
           [ Final Answer & Visualization ]       (Member 5 — Leng Vicheka)
```

---

## Project Structure

```
Random-Tree-Search-LLM/
├── app.py                          # Streamlit entry point
├── configs/
│   └── search_config.json          # Depth, branching factor, budget, model settings
├── data/
│   ├── mathematics.json
│   ├── logical_reasoning.json
│   └── game_of_24.json
├── experiments/
│   ├── run_baseline.py             # Direct LLM baseline
│   └── compare_methods.py          # Random Search vs BFS vs DFS vs Direct LLM
├── notebooks/
│   ├── 01_tree_generation.ipynb
│   ├── 02_search_algorithms.ipynb
│   └── 04_evaluation.ipynb
├── results/
│   └── figures/
├── src/
│   ├── __init__.py
│   ├── llm_client.py               # Ollama / LLM connection
│   ├── prompts.py                  # Prompt templates
│   ├── pipeline.py                 # End-to-end orchestration
│   ├── tree.py                     # TreeNode implementation
│   ├── tree_generator.py           # Random tree generation & expansion
│   ├── evaluator.py                # Answer validation
│   ├── metrics.py                  # Accuracy, time, nodes, LLM calls
│   ├── visualization.py            # Tree & results visualization
│   └── search/
│       ├── __init__.py
│       ├── base.py                 # Search interface & SearchResult
│       ├── random_search.py
│       ├── bfs.py
│       └── dfs.py
├── tests/
│   ├── test_tree.py
│   ├── test_search.py
│   ├── test_evaluator.py
│   └── test_visualization.py
├── assets/
│   └── images/
├── requirements.txt
└── README.md
```

---

## Modules

### Module 01 — LLM Integration (DOEUN BUNHENG)

| Task | Responsibility |
|---|---|
| 1.1 | Define project architecture |
| 1.2 | Initialize GitHub repository |
| 1.3 | Configure Ollama and LLM |
| 1.4 | Design candidate-generation prompts |
| 1.5 | Implement LLM branch generation |
| 1.6 | Implement direct LLM baseline |
| 1.7 | Integrate all team modules |
| 1.8 | Review pull requests |

Files: `src/llm_client.py`, `src/prompts.py`, `src/pipeline.py`, `experiments/run_baseline.py`, `configs/search_config.json`

**Output:** an LLM component that generates multiple candidate solution steps given the current node and its path.

### Module 02 — Tree Generation (Choub Botumraksa)

| Task | Responsibility |
|---|---|
| 2.1 | Research tree data structures |
| 2.2 | Implement `TreeNode` class |
| 2.3 | Implement parent-child relationships |
| 2.4 | Implement random tree generation |
| 2.5 | Implement node expansion |
| 2.6 | Implement path reconstruction |
| 2.7 | Test tree depth and branching factor |

Files: `src/tree.py`, `src/tree_generator.py`, `notebooks/01_tree_generation.ipynb`, `tests/test_tree.py`

**Output:** a working tree with configurable depth, branching factor, and node states.

### Module 03 — Core Search Engine (Lun Rathana)

| Task | Responsibility |
|---|---|
| 3.1 | Research randomized search |
| 3.2 | Implement Random Tree Search |
| 3.3 | Implement Breadth-First Search |
| 3.4 | Implement Depth-First Search |
| 3.5 | Implement search stopping conditions |
| 3.6 | Implement search budget and random seed |
| 3.7 | Record traversal paths and visited nodes |
| 3.8 | Test all search algorithms |

Files: `src/search/__init__.py`, `base.py`, `random_search.py`, `bfs.py`, `dfs.py`, `notebooks/02_search_algorithms.ipynb`, `tests/test_search.py`

**Output:** three working search algorithms using the same tree interface, each recording visit order.

### Module 04 — Experimental Analysis (Thean)

| Task | Responsibility |
|---|---|
| 4.1 | Prepare mathematics dataset |
| 4.2 | Prepare logical reasoning dataset |
| 4.3 | Prepare Game of 24 dataset |
| 4.4 | Implement answer validation |
| 4.5 | Implement evaluation metrics |
| 4.6 | Compare all four methods |
| 4.7 | Conduct repeated experiments |
| 4.8 | Analyze results and limitations |

Files: `data/*.json`, `src/evaluator.py`, `src/metrics.py`, `experiments/compare_methods.py`, `notebooks/04_evaluation.ipynb`, `tests/test_evaluator.py`

**Output:** a scientific comparison of the four methods.

### Module 05 — User Interface (Leng Vicheka)

| Task | Responsibility |
|---|---|
| 5.1 | Design Streamlit interface |
| 5.2 | Implement problem input |
| 5.3 | Implement algorithm selection |
| 5.4 | Visualize generated trees |
| 5.5 | Highlight visited branches |
| 5.6 | Display selected solution |
| 5.7 | Visualize experimental results |
| 5.8 | Prepare final live demonstration |

Files: `app.py`, `src/visualization.py`, `assets/images/`, `results/figures/`, `tests/test_visualization.py`

**Output:** an interactive Streamlit app with problem input, algorithm selection (Random / BFS / DFS), depth and branching controls, tree visualization, highlighted visited branches, and the selected solution.

---

## Methods Compared

| Method | Description |
|---|---|
| **Direct LLM** | Single prompt, single answer — the baseline with no search |
| **Random Search** | Repeatedly selects a random frontier node to expand until a solution is found or the budget ends |
| **BFS** | Expands nodes level by level; guarantees the shallowest solution |
| **DFS** | Expands the deepest node first; follows a branch to the limit before backtracking |

All four are compared on the same datasets and problem budgets.

---

## Datasets

| File | Task |
|---|---|
| `data/mathematics.json` | Arithmetic and word problems with verifiable numeric answers |
| `data/logical_reasoning.json` | Deduction and logical reasoning tasks |
| `data/game_of_24.json` | Game of 24 — use four numbers and basic operations to obtain 24 |

---

## Evaluation Metrics

| Metric | Definition |
|---|---|
| **Accuracy** | Fraction of problems solved correctly |
| **Time** | Wall-clock time per problem |
| **Nodes** | Number of tree nodes generated/expanded |
| **LLM calls** | Number of LLM requests issued |

Target comparison table:

| Method | Accuracy | Time | Nodes | LLM Calls |
|---|---|---|---|---|
| Direct LLM | TBD | TBD | — | TBD |
| Random Search | TBD | TBD | TBD | TBD |
| BFS | TBD | TBD | TBD | TBD |
| DFS | TBD | TBD | TBD | TBD |

---

## Setup

### Prerequisites

- Python 3.10+
- [Ollama](https://ollama.com/) installed and running locally
- A pulled model, e.g. `ollama pull qwen2.5:7b`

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

Edit `configs/search_config.json` to set the model, search depth, branching factor, node budget, and random seed.

---

## Usage

```bash
# Direct LLM baseline
python experiments/run_baseline.py

# Compare Random Search, BFS, and DFS
python experiments/compare_methods.py

# Launch the interactive app
streamlit run app.py

# Run the test suite
pytest
```

Planned interface in the Streamlit app:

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

## Development Workflow

1. Work only on your own feature branch (see table in [Team & Responsibilities](#team--responsibilities)).
2. Commit with clear messages and push your branch.
3. Open a pull request to `develop`; the project leader reviews and merges.
4. `develop` is the integration branch; `main` holds stable releases.

---

## 5-Day Timeline

| Day | Theme | Milestone |
|---|---|---|
| **Day 1** | Setup & Interface Contracts | Architecture frozen, repo scaffolded, branches created, interfaces agreed, datasets drafted |
| **Day 2** | Module Implementation | Each module works independently and passes its own unit tests |
| **Day 3** | Integration | One problem solved end-to-end through Direct LLM, Random Search, BFS, and DFS; live Streamlit app |
| **Day 4** | Experiments & Analysis | Full repeated experiments, comparison table, figures saved to `results/figures/` |
| **Day 5** | Finalization & Demo | Full test suite passes, README/report complete, `main` tagged `v1.0`, live demo rehearsed |

### Day-by-day detail

**Day 1 — Setup & Interface Contracts**

| Member | Deliverable |
|---|---|
| DOEUN BUNHENG | Architecture + interfaces on `develop`; `search_config.json`; skeleton LLM client; Ollama verified |
| Choub Botumraksa | `TreeNode` class and unit test skeleton |
| Lun Rathana | `BaseSearch` and `RandomSearch` skeleton |
| Thean | Datasets (≥10 problems each) and evaluator skeleton |
| Leng Vicheka | Running Streamlit page with mock data |

*Gate: interfaces agreed and pushed to `develop`; all feature branches created; each member has at least one commit.*

**Day 2 — Module Implementation**

| Member | Deliverable |
|---|---|
| DOEUN BUNHENG | Candidate-generation prompts, branch generation, direct LLM baseline |
| Choub Botumraksa | Tree generation, expansion, path reconstruction; `test_tree.py` passes |
| Lun Rathana | Random Search, BFS, DFS with stopping conditions, budget, seed; `test_search.py` passes |
| Thean | Answer validation, metric functions; `test_evaluator.py` passes |
| Leng Vicheka | Tree visualization, visited-branch highlighting, solution display |

*Gate: every module runs standalone against the Day-1 interfaces; unit tests green.*

**Day 3 — Integration**

| Member | Deliverable |
|---|---|
| DOEUN BUNHENG | `pipeline.py` orchestration; merge all branches into `develop` |
| Choub Botumraksa | Stable node expansion under all searches |
| Lun Rathana | Three algorithms operating on the live LLM-backed tree |
| Thean | Validator connected to the pipeline |
| Leng Vicheka | Live pipeline wired into the Streamlit app |

*Gate: one Game of 24 problem runs end-to-end through all four methods.*

**Day 4 — Experiments & Analysis**

| Member | Deliverable |
|---|---|
| Thean (lead) | `compare_methods.py` over all datasets with repeated seeds; complete results table and limitations analysis |
| Lun Rathana | Search correctness review; Random vs systematic comparison notes |
| Leng Vicheka | Figures in `results/figures/` and results view in the app |
| DOEUN BUNHENG | Prompt/config tuning based on runs |
| Choub Botumraksa | Large-tree performance checks |

*Gate: filled comparison table and all figures saved.*

**Day 5 — Finalization & Demo**

| Member | Deliverable |
|---|---|
| DOEUN BUNHENG | Final PR reviews, merge to `main`, tag `v1.0`, complete README |
| All members | Full `pytest` run green on `main` |
| Thean | Final evaluation report |
| Leng Vicheka | Demo script, live demonstration, recorded backup video |
| Choub Botumraksa / Lun Rathana | Slides on tree structure and search algorithms |

*Gate: live demo works, report complete, repository tagged and submitted.*

### Risk & Buffer Plan

| Risk | Mitigation | Owner |
|---|---|---|
| Ollama/LLM unavailable or slow during demo | Cache Day-4 results; backup video; mock LLM client option | DOEUN BUNHENG |
| Interface changes after Day 1 | Changes only via PR to `develop`, all members notified | DOEUN BUNHENG |
| Integration slips into Day 4 | Feature freeze at end of Day 2; Day 3 is dedicated solely to integration | All |
| Search budget exhausted before a solution | Log stopping conditions clearly; report failures honestly | Lun Rathana |
| Dataset/validation disagreements | Single validator contract agreed Day 1; Thean owns final decision | Thean |

---

## Mapping to Course Requirements

| Required activity | Responsible member |
|---|---|
| 1. Study tree structures and randomized search | Choub Botumraksa + Lun Rathana |
| 2. Implement random tree generation using Python | Choub Botumraksa |
| 3. Explore different branches and possible solutions | Lun Rathana |
| 4. Connect search with an LLM | DOEUN BUNHENG |
| 5. Test mathematics and logical reasoning tasks | Thean |
| 6. Compare randomized and systematic search | Thean + Lun Rathana |
| Final system and demonstration | All members + Leng Vicheka |
