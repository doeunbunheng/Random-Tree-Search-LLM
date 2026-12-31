"""Random Tree Search (Module 03 — Lun Rathana — Day 2)."""

from __future__ import annotations

from src.search.base import BaseSearch, ExpandFn, GoalFn, SearchResult
from src.tree import Tree


class RandomSearch(BaseSearch):
    """Selects a random expandable frontier node at each step.

    Day 2 — Module 03 (Lun Rathana). Implementation contract:

    - ``frontier`` starts as ``[tree.root_id]`` and ``rng`` is
      ``random.Random(self.seed)`` (deterministic for a fixed seed).
    - Loop while ``frontier`` is non-empty:

      1. If ``len(tree) >= max_nodes`` or ``llm_calls >= max_llm_calls``,
         stop with ``STOP_BUDGET_EXHAUSTED``.
      2. Pick a random index in ``frontier`` with ``rng.randrange`` and pop
         that node.
      3. Skip nodes at ``depth >= max_depth`` (dead ends, not expanded).
      4. Record the node in ``visit_order``, call ``expand(node)``, and
         increment ``llm_calls`` / ``nodes_expanded``.
      5. For each returned child: if ``is_solution(child)`` is true, return a
         solved result (see ``BaseSearch``). Otherwise, if
         ``child.depth < max_depth``, add it to ``frontier``.
    - When no expandable node remains, stop with ``STOP_FRONTIER_EMPTY``.
    """

    name = "random"

    def search(self, tree: Tree, expand: ExpandFn, is_solution: GoalFn) -> SearchResult:
        raise NotImplementedError(
            "Day 2 — Module 03 (Lun Rathana): implement RandomSearch.search"
        )
