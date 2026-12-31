# Setup and environment verification

This guide gets a new member from a clean machine to a passing test suite and
a running mock UI. It also records how Day 1 was verified.

Related docs: [Architecture](architecture.md) ·
[Interface contracts](interface_contracts.md) · [Contributing](contributing.md)

---

## 1. Tested setup (Day 1)

| Tool | Version used for verification |
|---|---|
| Python | 3.14.6 (3.10+ required; CI also runs 3.11 and 3.12) |
| Streamlit | 1.61.1 |
| requests | 2.34.2 |
| pytest | 9.1.1 |
| Ollama | 0.40.26 |
| Model | `qwen2.5:3b` (default in `configs/search_config.json`) |

---

## 2. Install Ollama and a model

1. Install Ollama from <https://ollama.com/download> and make sure the server
   is running (`ollama serve` if it is not started automatically).
2. Pull the model configured in `configs/search_config.json`:

```bash
ollama pull qwen2.5:3b
```

3. Confirm the server and model:

```bash
ollama list
```

The OpenAI-free HTTP API used by the project listens on
`http://localhost:11434` by default.

---

## 3. Clone and create a Python environment

```bash
git clone https://github.com/doeunbunheng/Random-Tree-Search-LLM.git
cd Random-Tree-Search-LLM
git checkout develop
```

Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

If PowerShell blocks the activation script for the current session:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

macOS / Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Each member then switches to their own feature branch
(see [Contributing](contributing.md)).

---

## 4. Configuration

Settings live in `configs/search_config.json` and are loaded by
`src.config.load_config()`. Default values:

| Setting | Default | Meaning |
|---|---|---|
| `model` | `qwen2.5:3b` | Ollama model name |
| `base_url` | `http://localhost:11434` | Ollama server URL |
| `temperature` | `0.7` | Sampling temperature |
| `max_depth` | `3` | Tree depth below the root |
| `branching_factor` | `3` | Candidate steps requested per expansion |
| `max_nodes` | `40` | Total nodes allowed, including the root |
| `max_llm_calls` | `40` | LLM requests allowed per run |
| `seed` | `42` | Random seed |
| `request_timeout` | `120` | Seconds before an LLM request times out |

Depth 3 with branching 3 gives a full tree of
`1 + 3 + 9 + 27 = 40` nodes, which is the value shown in the UI.

---

## 5. Verify the installation

Run these four commands from the repository root.

### 5.1 Environment check

```bash
python scripts/check_environment.py
```

Expected output on a working machine:

```
Random Tree Search - environment check
[OK  ] Python 3.10+ - found 3.14.6
[OK  ] package: streamlit
[OK  ] package: requests
[OK  ] package: pytest
[OK  ] config - model=qwen2.5:3b, depth=3, branching=3, max_nodes=40, full_tree_nodes=40
[OK  ] file: app.py
[OK  ] file: configs/search_config.json
[OK  ] file: data/mathematics.json
[OK  ] file: data/logical_reasoning.json
[OK  ] file: data/game_of_24.json
[OK  ] Ollama server - http://localhost:11434
[OK  ] Ollama models - qwen2.5:3b, ...
[OK  ] configured model - qwen2.5:3b
Environment ready.
```

The script exits with code `0` when everything required is ready, otherwise
`1`.

### 5.2 Test suite

```bash
python -m pytest
```

On Day 1 all implemented tests pass; tests for Day 2-3 stubs are marked
`skip` with a reason naming the owner and task. To see the reasons:

```bash
python -m pytest -rs
```

To run one module's tests, for example:

```bash
python -m pytest tests/test_llm_client.py -q
```

The real-Ollama test is opt-in:

```powershell
$env:RUN_OLLAMA_TESTS = "1"
python -m pytest tests/test_llm_client.py -q -k real
```

```bash
RUN_OLLAMA_TESTS=1 python -m pytest tests/test_llm_client.py -q -k real
```

### 5.3 Direct LLM baseline

```bash
python experiments/run_baseline.py --dataset data/mathematics.json --limit 1
```

Verified Day 1 output (timings depend on your hardware):

```
Model: qwen2.5:3b | Dataset: mathematics.json | Problems: 1

[math_001] What is 17 + 26?
  parsed answer : 43
  expected      : 43
  time          : 13.10s | llm_calls: 1
```

A useful check is that `parsed answer` matches `expected` and that
`llm_calls` is `1`.

### 5.4 Mock Streamlit UI

```bash
streamlit run app.py
```

Open <http://localhost:8501>. The Day 1 page shows the problem input, the
Random / BFS / DFS algorithm selector, depth and branching controls, the live
"Maximum possible nodes in a full tree" value (40 for defaults), a mock search
tree, and an example solution. Everything on this page is fixed mock data.

---

## 6. Troubleshooting

| Symptom | Fix |
|---|---|
| `Ollama server not reachable` | Start the Ollama app or run `ollama serve`; confirm `http://localhost:11434/api/tags` responds |
| `configured model ... run: ollama pull ...` | Run `ollama pull qwen2.5:3b` or change `model` in the config |
| Baseline prints an LLM error | Check `ollama list` and the server log; raise `request_timeout` for slow machines |
| `streamlit` or `pytest` not recognised | Activate the virtual environment and reinstall with `pip install -r requirements.txt` |
| PowerShell will not activate `.venv` | Run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in the same terminal, then activate |
| Port 8501 already in use | Run `streamlit run app.py --server.port 8502` |
| Tests fail on a fresh clone | Confirm you are on the right branch and run `python -m pytest` from the repository root |

---

## 7. Daily command cheat sheet

```bash
python scripts/check_environment.py     # verify local setup
python -m pytest                        # run tests
python experiments/run_baseline.py      # direct LLM baseline (needs Ollama)
streamlit run app.py                    # mock/live UI
git status                              # check your branch state
```
