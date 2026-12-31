# Contributing and review guide

How the five members work in parallel without breaking each other's modules.

Related docs: [Architecture](architecture.md) ·
[Interface contracts](interface_contracts.md) · [Setup](setup.md)

---

## 1. Ownership map

| Member | Module | Branch | Primary files |
|---|---|---|---|
| DOEUN BUNHENG | 01 — LLM Integration & lead | `feature/llm-integration` | `src/llm_client.py`, `src/prompts.py`, `src/pipeline.py`, `src/config.py`, `experiments/run_baseline.py`, `configs/search_config.json` |
| Choub Botumraksa | 02 — Tree Generation | `feature/tree-generation` | `src/tree.py`, `src/tree_generator.py`, `tests/test_tree.py`, `notebooks/01_tree_generation.ipynb` |
| Lun Rathana | 03 — Core Search Engine | `feature/search-algorithms` | `src/search/`, `tests/test_search.py`, `notebooks/02_search_algorithms.ipynb` |
| Thean | 04 — Experimental Analysis | `feature/evaluation` | `data/`, `src/evaluator.py`, `src/metrics.py`, `experiments/compare_methods.py`, `tests/test_evaluator.py`, `notebooks/04_evaluation.ipynb` |
| Leng Vicheka | 05 — User Interface | `feature/visualization` | `app.py`, `src/visualization.py`, `tests/test_visualization.py`, `assets/`, `results/figures/` |

Rules of thumb:

- Only the owner edits their module's files on their branch.
- Shared docs (`README.md`, `docs/`) and CI config are maintained by the lead.
- If your work needs a change in someone else's file, open an issue or ask in
  the group chat; do not edit it directly.

---

## 2. Branch model

```
main      ← stable releases only (tagged v1.0 on Day 5)
  ▲
develop   ← integration branch (default branch); reviewed PRs land here
  ▲
feature/* ← one branch per member; all created from Day-1 develop
```

- Never commit directly to `main`.
- Do not push unreviewed work to `develop`; open a pull request.
- Rebase or merge `develop` into your feature branch when it moves ahead so
  conflicts stay small.

### First time on your branch

```bash
git fetch origin
git checkout feature/<your-branch>   # already exists on the remote
```

### Staying in sync

```bash
git checkout develop
git pull origin develop
git checkout feature/<your-branch>
git merge develop
```

---

## 3. Daily workflow

1. Pick your next task from the timeline (Task IDs such as `2.4`).
2. Make a small, focused change on your feature branch.
3. Run the tests and any notebook/app check relevant to your module.
4. Commit with a clear message (see conventions below).
5. Push your branch and open a pull request to `develop`.
6. The project leader reviews; address comments on the same branch; the PR is
   merged when the checklist is complete.

### Verification before every commit

```bash
python -m pytest                 # full suite (must stay green)
python -m pytest -rs             # list skipped tests and their reasons
streamlit run app.py             # if you touched the UI or visualization
python experiments/run_baseline.py   # if you touched the LLM path (needs Ollama)
```

Turn a skipped test into a real one when you implement its task: delete the
`@pytest.mark.skip` decorator and make the assertions pass. Do not leave skip
markers for finished work.

---

## 4. Commit message conventions

Use `type(scope): short summary` in the imperative mood.

| Type | When to use |
|---|---|
| `feat` | New behaviour or implementation |
| `fix` | Bug fix |
| `test` | Adding or updating tests only |
| `docs` | Documentation only |
| `refactor` | Restructuring without behaviour change |
| `chore` | Repository housekeeping, CI, tooling |

Scopes: `llm`, `tree`, `search`, `evaluation`, `ui`, `config`, `docs`, `ci`,
`scripts`.

Examples:

```
feat(search): implement BFS with budget and stop reasons
feat(tree): implement expand_node and random tree generation
feat(evaluation): validate Game of 24 expressions
fix(llm): handle empty candidate responses
test(search): cover seed reproducibility and depth limits
docs(ui): add screenshots to the README
```

Guidelines:

- One logical change per commit; do not mix module work with formatting churn.
- Keep the summary under ~72 characters; add a body for non-obvious reasons.
- Reference task IDs in the body when useful, e.g. `Task 3.3-3.6`.

---

## 5. Pull requests

- Base branch: `develop`. Title follows the commit convention.
- Keep PRs small enough to review (ideally one module task or a small group).
- Use the pull request template; tick only checks you actually ran.
- Include a short "How to test" section with the exact commands.
- UI changes: attach a screenshot or short recording to the PR.
- Interface changes: describe the change, update
  `docs/interface_contracts.md`, and get explicit agreement from all members
  before merging.

### Review checklist (project leader)

1. Scope: only the owner's files and the intended task are touched.
2. Contracts: no frozen signature/field was renamed or removed.
3. Tests: new behaviour has tests; the full suite passes; no skip was added
   to hide a failure.
4. Correctness: budgets, seeds, and stop reasons are respected where relevant.
5. Honesty: no hard-coded answers or faked results; mock data is labelled.
6. Secrets and junk: no tokens, `.env`, `.venv`, caches, or large artifacts.
7. Docs: README or docs updated when behaviour or usage changed.

Review responses: approve, request changes with specifics, or comment. The
author pushes follow-up commits to the same branch.

---

## 6. Definition of done

A task is done when:

- [ ] The implementation follows the frozen interface contracts.
- [ ] Unit tests cover the new behaviour and the full suite passes locally.
- [ ] The relevant notebook or app path works end to end.
- [ ] Docstrings and docs describe inputs, outputs, and failure cases.
- [ ] No unrelated files or secrets are committed.
- [ ] The PR is reviewed and merged into `develop`.

---

## 7. Interface change policy

Interfaces were frozen on Day 1. After that:

- Additive changes (new optional parameter with a default, new helper, new
  status constant) still need a PR to `develop`, an update to
  `docs/interface_contracts.md`, and a notice to all members.
- Renaming or removing a field or signature is not allowed after Day 1
  without written agreement from the whole team on the PR.
- If you discover a contract problem, raise it immediately — early small
  changes are cheaper than late integration bugs.

---

## 8. What not to commit

- `.venv/`, `venv/`, `__pycache__/`, `.pytest_cache/`, `.ipynb_checkpoints/`
- `.streamlit/secrets.toml`, `.env`, API keys or tokens
- Ollama model files or caches
- Large raw experiment dumps (use `results/raw/`, which is ignored)
- Personal notes or unrelated course files

Tracked figures belong in `results/figures/` (keep `.gitkeep`).

---

## 9. Communication and blockers

- Use GitHub issues for bugs and blockers: title
  `[M<module>] short description`, body with steps to reproduce and the
  command output.
- Tag the module owner in the issue or group chat; do not wait silently on a
  blocker.
- Report interface problems in the issue and mention the affected modules.
- At the end of each day, confirm the Day gate in the timeline:
  `pytest` green, branch pushed, PR opened or updated.
