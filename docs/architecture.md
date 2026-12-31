# Architecture and data flow

Status: Day 1 baseline (frozen interfaces). Owner: DOEUN BUNHENG (Module 01).

Related docs: [Interface contracts](interface_contracts.md) ·
[Setup](setup.md) · [Contributing](contributing.md)

---

## 1. Design goals

| Goal | How the design supports it |
|---|---|
| Parallel development by 5 members | Frozen Day-1 interfaces; each module owns separate files and a feature branch |
| Search controls cost | The search engine decides when the LLM is called, not the LLM wrapper or UI |
| Consistent comparison | Direct LLM, Random, BFS, and DFS all produce the same `ProblemResult` record |
| Reproducibility | One `SearchConfig`, fixed random seed, explicit LLM-call counting, local Ollama model |
| Replaceable parts | LLM transport, tree, search, evaluator, and visualization are separated behind small contracts |
| Offline testing | `MockLLMClient` and seeded random trees let tests and the UI run without Ollama |

---

## 2. Components

| Component | Files | Owner | Responsibility |
|---|---|---|---|
| Configuration | `src/config.py`, `configs/search_config.json` | DOEUN BUNHENG (M1) | One validated `SearchConfig` shared by all modules |
| LLM transport | `src/llm_client.py` | DOEUN BUNHENG (M1) | Talk to Ollama; count requests; offline mock client |
| Prompts | `src/prompts.py` | DOEUN BUNHENG (M1) | Candidate-generation and direct-answer prompts; response parsers |
| Tree structure | `src/tree.py` | Choub Botumraksa (M2) | `TreeNode` and `Tree` with parent/child links and path helpers |
| Tree generation | `src/tree_generator.py` | Choub Botumraksa (M2) | Attach LLM candidates as children; random trees for tests |
| Search engine | `src/search/` | Lun Rathana (M3) | Random Search, BFS, DFS; budgets, seeds, stop reasons, visit order |
| Orchestration | `src/pipeline.py` | DOEUN BUNHENG (M1) | Run one problem through Direct LLM or search; build `ProblemResult` |
| Evaluation | `src/evaluator.py`, `src/metrics.py` | Thean (M4) | Validate answers per task type; aggregate metrics |
| Datasets | `data/*.json` | Thean (M4) | Mathematics, logical reasoning, Game of 24 problems |
| Experiments | `experiments/*.py` | Thean + DOEUN BUNHENG | Baseline script; full method comparison on Day 4 |
| Visualization & UI | `src/visualization.py`, `app.py` | Leng Vicheka (M5) | Tree rendering, visited/solution highlighting, interactive app |

---

## 3. Component diagram

```mermaid
flowchart TD
    UI["Streamlit app (M5)"] --> PIPE["Pipeline (M1)"]
    PIPE --> LLM["LLM client (M1)"]
    PIPE --> PROMPTS["Prompts and parsers (M1)"]
    PIPE --> SEARCH["Search engine (M3)"]
    PIPE --> TREE["Tree and TreeNode (M2)"]
    PIPE --> EVAL["Evaluator (M4)"]
    SEARCH --> TREE
    EVAL --> METRICS["Metrics (M4)"]
    VIS["tree_to_mermaid (M5)"] --> TREE
    UI --> VIS
    LLM --> OLLAMA[("Ollama server")]
```

Dependency direction is always downward in this diagram: the UI and
experiments call the pipeline; the pipeline calls the modules; the modules do
not call the UI. The search engine never imports the LLM client directly — it
receives `expand` and `is_solution` callbacks from the pipeline.

---

## 4. End-to-end search loop

```mermaid
sequenceDiagram
    participant U as UI / experiment
    participant P as Pipeline
    participant S as Search engine
    participant T as Tree
    participant L as Ollama
    participant E as Evaluator

    U->>P: solve(problem, method)
    P->>T: create root from problem
    P->>S: get_search(method, config)
    P->>S: search(tree, expand, is_solution)
    loop frontier not empty and budget remains
        S->>S: select an expandable node (Random / BFS / DFS)
        S->>P: expand(node)
        P->>L: generate(candidate prompt)
        L-->>P: numbered candidate list
        P->>P: parse_candidates()
        P->>T: expand_node(node, candidates)
        P-->>S: new children
        S->>E: is_solution(child) for each new child
        E-->>S: True or False
    end
    S-->>P: SearchResult (solved, paths, visit_order, counts, stop_reason)
    P-->>U: ProblemResult
```

### Responsibilities inside the loop

- **Pipeline** builds prompts, calls the LLM exactly once per `expand`, parses
  candidates, attaches children, and records the run as a `ProblemResult`.
- **Search engine** selects the next node, enforces budgets and depth limits,
  calls `is_solution` on new children, and decides when exploration stops.
- **Tree / tree_generator** stores nodes, links parents and children, and
  rebuilds root-to-node paths.
- **Evaluator** answers only "does this node's path solve the problem?" and
  never raises for malformed candidate answers.

Exact callback and budget rules are listed in
[Interface contracts § Search engine](interface_contracts.md#search-engine).

---

## 5. Direct LLM baseline

```mermaid
sequenceDiagram
    participant P as Pipeline
    participant L as Ollama
    participant E as Evaluator
    P->>L: generate(direct prompt)
    L-->>P: reasoning + "Final answer: ..."
    P->>P: parse_final_answer()
    P->>E: validate_answer(problem, answer)
    E-->>P: True or False
    P-->>P: ProblemResult(method="direct", nodes_total=1, llm_calls=1)
```

The baseline isolates the value of search: it costs one LLM call and has no
tree, so its `nodes_total` is 1 and `nodes_expanded` is 0.

---

## 6. Core data model

| Record | Produced by | Purpose |
|---|---|---|
| `SearchConfig` | `src/config.py` | Frozen settings: model, budgets, depth, branching, seed, timeout |
| `TreeNode` / `Tree` | `src/tree.py` | Reasoning tree: states, parent/child links, status, metadata |
| `SearchResult` | `src/search/base.py` | Outcome of one search: solved, solution path, visit order, counts, stop reason |
| `ProblemResult` | `src/pipeline.py` | Outcome of one method on one problem — the record used by metrics and the UI |

Naming is aligned across records: `nodes_total` includes the root and is
compared with `max_nodes`; `llm_calls` counts `expand` calls (one LLM request
per expansion); `visit_order` lists processed node ids with the solution node
appended last.

---

## 7. Evaluation flow

```
data/*.json  ──►  Pipeline.solve(problem, method) for method in [direct, random, bfs, dfs]
                        │
                        ▼
                 list[ProblemResult]
                        │
                        ├──► src/evaluator.py   (answer correctness per problem)
                        └──► src/metrics.py     (accuracy, avg time, avg nodes, avg LLM calls)
                        │
                        ▼
            experiments/compare_methods.py + results/figures/
```

The four methods always run on the same problem records and the same
`SearchConfig` values, so differences come from the method itself.

---

## 8. Error handling and failure modes

| Situation | Behaviour |
|---|---|
| Ollama unreachable or HTTP error | `OllamaClient` raises `LLMError` with a short reason; scripts print the error and exit non-zero |
| Model not pulled | `scripts/check_environment.py` warns and prints `ollama pull <model>` |
| LLM returns no usable candidates | Search receives an empty child list; node is simply a dead end and exploration continues or ends with `frontier_empty` |
| Malformed candidate answer | `validate_answer` returns `False`; it never raises |
| Unknown method or algorithm name | `Pipeline.solve` / `get_search` raise `ValueError` with the allowed values |
| Budget reached | Search stops with stop reason `budget_exhausted`; the run is still recorded as unsolved |
| Depth limit reached | Nodes at `depth >= max_depth` are never expanded; they become dead ends |
| Demo without network/Ollama | Use cached Day-4 results or `MockLLMClient` for the UI demo |

---

## 9. Extension points

- **New search algorithm:** subclass `BaseSearch` in `src/search/`, implement
  `search`, add it to `_REGISTRY` and `ALGORITHMS` in `src/search/__init__.py`,
  and add tests in `tests/test_search.py`.
- **New dataset type:** add the JSON file under `data/`, extend the evaluator
  dispatch in `src/evaluator.py`, document the record schema in
  [Interface contracts § Datasets](interface_contracts.md#datasets), and add a
  validation test.
- **Different LLM backend:** implement `generate(prompt, *, system=None)` and
  a `call_count` property matching the `LLMClient` protocol.
- **Richer visualization:** `tree_to_mermaid` already accepts `visited_ids`
  and `solution_path`; additional views belong in `src/visualization.py`.

---

## 10. Constraints and non-goals

- Local Ollama models only; no hosted API keys are part of the design.
- Reasoning trees stay small by design: depth 3 and branching 3 give a full
  tree of 40 nodes, matching the default `max_nodes`.
- The project compares search strategies; it does not train or fine-tune LLMs.
- Datasets are small and curated for a 5-day course project, not benchmarks.
- `main` only receives fully integrated, tested milestones; development
  integrates through `develop`.
