# Interface contracts (frozen Day 1)

These are the agreed boundaries between the five modules. Every stub in the
repository already matches this document. **Do not change a signature or a
field name without a pull request to `develop` and notifying all members.**

Related docs: [Architecture](architecture.md) · [Setup](setup.md) ·
[Contributing](contributing.md)

---

## Configuration

File: `src/config.py` · Owner: Module 01 (DOEUN BUNHENG)

```python
from src.config import SearchConfig, load_config

config = load_config()            # default: configs/search_config.json
config = load_config("path.json") # custom path
```

| Field | Type | Default | Constraint |
|---|---|---|---|
| `model` | `str` | `"qwen2.5:3b"` | non-empty |
| `base_url` | `str` | `"http://localhost:11434"` | non-empty |
| `temperature` | `float` | `0.7` | `0.0 <= temperature <= 2.0` |
| `max_depth` | `int` | `3` | `>= 1` |
| `branching_factor` | `int` | `3` | `>= 1` |
| `max_nodes` | `int` | `40` | `>= 1`; includes the root |
| `max_llm_calls` | `int` | `40` | `>= 1` |
| `seed` | `int` | `42` | any integer |
| `request_timeout` | `int` | `120` | `> 0` (seconds) |

- `SearchConfig` is a frozen dataclass; use `config.to_dict()` for
  serialization.
- `config.max_tree_nodes` returns the size of a full tree:
  `(branching_factor ** (max_depth + 1) - 1) // (branching_factor - 1)`
  when `branching_factor > 1`, else `max_depth + 1`.
  Example: depth 3, branching 3 → **40** (the value shown in the UI).
- `load_config` raises `FileNotFoundError` for a missing file, `TypeError`
  for unknown keys, and `ValueError` for invalid values.

---

## Tree

Files: `src/tree.py`, `src/tree_generator.py` · Owner: Module 02 (Choub Botumraksa)

### `TreeNode` fields (frozen)

| Field | Type | Default | Meaning |
|---|---|---|---|
| `id` | `str` | required | Unique within the tree (`"n0"`, `"n1"`, ...) |
| `state` | `str` | required | Text state shown to the LLM and the user |
| `parent_id` | `str \| None` | `None` | Parent node id; `None` only for the root |
| `depth` | `int` | `0` | Distance from the root (root = 0) |
| `children` | `list[str]` | `[]` | Child ids in creation order |
| `status` | `str` | `"open"` | `open` / `expanded` / `solution` / `dead_end` |
| `score` | `float \| None` | `None` | Optional evaluator or heuristic score |
| `metadata` | `dict[str, Any]` | `{}` | Prompt, raw LLM response, or other extra data |

Status constants in `src/tree.py`: `STATUS_OPEN`, `STATUS_EXPANDED`,
`STATUS_SOLUTION`, `STATUS_DEAD_END`.

### `Tree` API (implemented)

```python
tree = Tree(root_state="Use 2, 3, 4 and 5 to obtain 24.", root_id="n0")
child = tree.add_node("(5 - 2)", tree.root_id, metadata={"source": "llm"})
```

| Method / property | Behaviour |
|---|---|
| `tree.root_id` | Id of the root (`"n0"` by default) |
| `tree.root` | Root `TreeNode` |
| `len(tree)` | Total number of nodes |
| `iter(tree)` | Iterates nodes in creation order |
| `node_id in tree` | Membership test |
| `tree.get(node_id)` | Returns the node; `KeyError` if missing |
| `tree.add_node(state, parent_id, *, metadata=None, status=STATUS_OPEN)` | Creates and attaches a child; `KeyError` if parent is missing; auto ids `n1`, `n2`, ... |
| `tree.children(node_id)` | Child nodes in creation order |
| `tree.path(node_id)` | Nodes from root to `node_id`, inclusive |
| `tree.path_states(node_id)` | State strings from root to `node_id` |
| `tree.to_dict()` | `{"root_id": str, "nodes": [node dicts]}` for JSON export |

Invariants: the root has `depth == 0` and `parent_id is None`; every child id
appears in its parent's `children`; `depth == parent.depth + 1`.

### `src/tree_generator.py` (implement on Day 2)

```python
expand_node(tree, node_id, candidates, *, metadata=None) -> list[TreeNode]
generate_random_tree(max_depth=3, branching_factor=3, *, seed=None, state_factory=None) -> Tree
```

- `expand_node`: creates one child per candidate in order (with matching
  metadata entries when supplied), sets the expanded node's status to
  `STATUS_EXPANDED`, and returns the new children.
- `generate_random_tree`: root at depth 0; every node at `depth < max_depth`
  gets a random number of children in `[0, branching_factor]`; same seed →
  identical tree; optional `state_factory(depth, node_index) -> str` builds
  labels; no node deeper than `max_depth`.

---

## Search engine

Files: `src/search/` · Owner: Module 03 (Lun Rathana)

```python
from src.search import ALGORITHMS, get_search

search = get_search("bfs", config)              # random | bfs | dfs
search = get_search("dfs", config, max_nodes=20) # per-run overrides
result = search.search(tree, expand, is_solution)
```

- `ALGORITHMS == ("random", "bfs", "dfs")`; unknown names raise `ValueError`.
- `BaseSearch.__init__(*, max_depth=3, max_nodes=40, max_llm_calls=40, seed=None)`
  and `BaseSearch.from_config(config, **overrides)` are provided.
- Callbacks supplied by the pipeline:
  - `expand(node: TreeNode) -> list[TreeNode]` — generates candidates with one
    LLM call, attaches them to `tree`, returns the **new** children.
  - `is_solution(node: TreeNode) -> bool` — validates the node's complete path.

### `SearchResult` fields

| Field | Type | Default | Meaning |
|---|---|---|---|
| `algorithm` | `str` | required | `"random"` / `"bfs"` / `"dfs"` |
| `solved` | `bool` | `False` | Whether a solution was found |
| `solution_node_id` | `str \| None` | `None` | Id of the solution node |
| `solution_path` | `list[str]` | `[]` | Node ids root → solution |
| `visit_order` | `list[str]` | `[]` | Processed node ids; solution node appended last |
| `nodes_total` | `int` | `0` | Nodes in the tree when search stops (includes root) |
| `nodes_expanded` | `int` | `0` | Nodes passed to `expand` |
| `llm_calls` | `int` | `0` | `expand` calls made |
| `elapsed_seconds` | `float` | `0.0` | Wall-clock duration of `search` |
| `stop_reason` | `str` | `"frontier_empty"` | `solution_found` / `budget_exhausted` / `frontier_empty` |

Stop-reason constants: `STOP_SOLUTION_FOUND`, `STOP_BUDGET_EXHAUSTED`,
`STOP_FRONTIER_EMPTY`. A helper `solution_result(...)` in `src/search/base.py`
builds the solved result and sets `STATUS_SOLUTION`.

### Rules every algorithm must follow

1. Start from `tree.root`; operate on the same `Tree` instance.
2. Before each expansion, stop with `STOP_BUDGET_EXHAUSTED` if
   `len(tree) >= max_nodes` or `llm_calls >= max_llm_calls`.
3. Never expand a node with `depth >= max_depth`.
4. After `expand(node)`, call `is_solution(child)` on every returned child.
   If true: mark it `STATUS_SOLUTION`, append its id to `visit_order`, and
   return a solved result with `solution_path = [n.id for n in tree.path(child.id)]`.
5. Append each expanded node id to `visit_order`; increment `llm_calls` and
   `nodes_expanded` once per `expand` call.
6. Stop with `STOP_FRONTIER_EMPTY` when no expandable node remains.

| Algorithm | Frontier | Selection |
|---|---|---|
| `random` | list of expandable node ids | Uniform random pick with `random.Random(seed)` |
| `bfs` | FIFO `collections.deque` | `popleft()`; children appended right |
| `dfs` | LIFO list (stack) | `pop()`; children pushed in reverse order |

---

## LLM client

File: `src/llm_client.py` · Owner: Module 01 (DOEUN BUNHENG)

```python
from src.llm_client import OllamaClient, MockLLMClient, LLMClient, LLMError

llm = OllamaClient(
    model="qwen2.5:3b",
    base_url="http://localhost:11434",
    temperature=0.7,
    seed=42,
    timeout=120,
)
text = llm.generate("prompt text", system="optional system prompt")
calls = llm.call_count
```

- `OllamaClient`: uses `POST {base_url}/api/chat` with `stream: False` and
  options `temperature` (+ `seed` when set). `is_available()` checks
  `GET /api/tags`; `list_models()` returns installed model names.
- On connection failure, non-2xx HTTP status, or unexpected JSON,
  `generate` raises `LLMError`. `call_count` increments for every attempted
  `generate` call (not for health checks).
- `MockLLMClient(responses=None, default="1. Step one\n2. Step two\n3. Step three")`:
  offline stand-in; returns queued responses in order, then `default`; records
  `prompts`; increments `call_count`.
- Both satisfy the runtime-checkable `LLMClient` protocol
  (`call_count` property + `generate(prompt, *, system=None)`).

---

## Prompts and parsers

File: `src/prompts.py` · Owner: Module 01 (DOEUN BUNHENG)

| Function / constant | Contract |
|---|---|
| `CANDIDATE_SYSTEM_PROMPT` | System message for candidate generation |
| `DIRECT_SYSTEM_PROMPT` | System message for direct answers |
| `build_candidate_prompt(problem, path, n_candidates) -> str` | Includes the problem, numbered reasoning history, and asks for `n_candidates` next steps |
| `build_direct_prompt(problem) -> str` | Asks for step-by-step reasoning ending with `Final answer: <answer>` |
| `parse_candidates(text, max_candidates) -> list[str]` | Extracts numbered/bullet lines (fallback: plain lines), deduplicates, preserves order, respects the limit |
| `parse_final_answer(text) -> str` | Text after the last `Final answer:` marker; fallback: last non-empty line |

---

## Pipeline

File: `src/pipeline.py` · Owner: Module 01 (DOEUN BUNHENG)

### `ProblemResult` fields

| Field | Type | Default | Meaning |
|---|---|---|---|
| `method` | `str` | required | `direct` / `random` / `bfs` / `dfs` |
| `problem` | `str` | required | Problem statement text |
| `problem_id` | `str \| None` | `None` | Dataset id (e.g. `"math_001"`) |
| `solved` | `bool` | `False` | Correctness from the evaluator |
| `answer` | `str \| None` | `None` | Parsed final answer / solution expression |
| `solution_path` | `list[str]` | `[]` | Node ids root → solution (empty for direct) |
| `visit_order` | `list[str]` | `[]` | Search visit order (empty for direct) |
| `nodes_total` | `int` | `0` | Including the root; `1` for direct |
| `nodes_expanded` | `int` | `0` | Nodes expanded; `0` for direct |
| `llm_calls` | `int` | `0` | LLM requests issued |
| `elapsed_seconds` | `float` | `0.0` | Wall-clock time |
| `stop_reason` | `str` | `""` | Search stop reason or `""` for direct |

### `Pipeline`

```python
pipeline = Pipeline(llm, config)
result = pipeline.solve(problem, method="random")  # dispatch
```

- `solve(problem, method)` dispatches `direct` → `solve_direct` and
  `random` / `bfs` / `dfs` → `solve_with_search`; other names raise `ValueError`.
- `solve_direct(problem)` — **Day 2 (Module 01)**: one direct prompt, one LLM
  call, `parse_final_answer`, `validate_answer`, `ProblemResult(method="direct")`.
- `solve_with_search(problem, algorithm)` — **Day 3 (Module 01)**, integrating
  Modules 02–04: root tree from the problem; `get_search(algorithm, config)`;
  `expand` builds the candidate prompt from `tree.path_states(node.id)`, calls
  the LLM once, parses candidates, calls `expand_node`; `is_solution` calls
  `validate_answer(problem, node.state)`; copy `SearchResult` into
  `ProblemResult`.

---

## Evaluator and metrics

Files: `src/evaluator.py`, `src/metrics.py` · Owner: Module 04 (Thean)

- `validate_answer(problem: dict, answer: str) -> bool` — **Day 2**.
  Dispatches on `problem["type"]`; returns `True` only for a correct answer and
  never raises on malformed candidate answers.
  - `mathematics`: numeric comparison with a small tolerance.
  - `logical_reasoning`: normalized text comparison (trimmed, case-insensitive,
    outer punctuation ignored).
  - `game_of_24`: parse the arithmetic expression; it must use each number in
    `problem["numbers"]` exactly once and evaluate to 24.
- `MetricSummary` dataclass fields: `method`, `total`, `solved`, `accuracy`,
  `avg_time_seconds`, `avg_nodes`, `avg_llm_calls`.
- `summarize(method, results) -> MetricSummary` — **Day 2**. Accepts
  `ProblemResult`-like records exposing `solved`, `elapsed_seconds`,
  `nodes_total`, `llm_calls`; empty input returns zero-valued averages.
  `avg_nodes` averages `nodes_total`.

---

## Datasets

Folder: `data/` · Owner: Module 04 (Thean)

Each file is a JSON array with at least 10 records and unique ids.

### Common fields (all files)

| Field | Type | Meaning |
|---|---|---|
| `id` | `str` | Unique id: `math_###`, `logic_###`, `g24_###` |
| `type` | `str` | `mathematics` / `logical_reasoning` / `game_of_24` |
| `problem` | `str` | Problem statement sent to the LLM |
| `answer` | `str` | Reference answer used by the validator |

### Extra fields for `game_of_24.json`

| Field | Type | Meaning |
|---|---|---|
| `numbers` | `list[int]` | The four numbers that must each be used once |
| `example_solution` | `str` | Reference expression (for humans; not used for grading) |

```json
{
  "id": "g24_001",
  "type": "game_of_24",
  "problem": "Use the numbers 2, 3, 4 and 5 exactly once, with +, -, *, / and parentheses, to obtain 24.",
  "numbers": [2, 3, 4, 5],
  "answer": "24",
  "example_solution": "((5 - 2) + 3) * 4"
}
```

---

## Visualization

File: `src/visualization.py` · Owner: Module 05 (Leng Vicheka)

```python
from src.visualization import tree_to_mermaid

diagram = tree_to_mermaid(
    tree,
    visited_ids=["n0", "n1", "n4", "n6"],
    solution_path=["n0", "n1", "n4", "n6"],
)
st.mermaid_chart(diagram)
```

- Returns a Mermaid `graph TD` definition for `st.mermaid_chart`.
- Styles: `root` (slate), `open` (white), `visited` (blue — in `visited_ids`),
  `solution` (green — in `solution_path`, takes precedence over visited).
- Node labels are single-line truncated to `max_label_chars` (default 42) and
  escaped for double-quoted Mermaid labels.

---

## Change policy

1. Interfaces in this document are frozen from Day 1.
2. Additive changes (new optional parameter with a default, new helper, new
   status value) still require a PR to `develop`, an update to this file, and a
   message to all members.
3. Renaming or removing a field/signature breaks other modules and is not
   allowed after Day 1 unless the team agrees in writing on the PR.
4. Module owners implement their stubs on their own feature branch; the
   project leader integrates and reviews.
