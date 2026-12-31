"""Breadth-First Search (Module 03 — Lun Rathana — Day 2)."""

from __future__ import annotations

from src.search.base import BaseSearch, ExpandFn, GoalFn, SearchResult
from src.tree import Tree


class BFS(BaseSearch):
    """Expands nodes level by level using a FIFO queue.

    Day 2 — Module 03 (Lun Rathana). Implementation contract:

    - ``frontier`` is a ``collections.deque`` starting with ``tree.root_id``.
    - Loop while ``frontier`` is non-empty:

      1. If ``len(tree) >= max_nodes`` or ``llm_calls >= max_llm_calls``,
         stop with ``STOP_BUDGET_EXHAUSTED``.
      2. Pop the leftmost node with ``popleft()``.
      3. Skip nodes at ``depth >= max_depth`` (dead ends, not expanded).
      4. Record the node in ``visit_order``, call ``expand(node)``, and
         increment ``llm_calls`` / ``nodes_expanded``.
      5. For each returned child: if ``is_solution(child)`` is true, return a
         solved result (see ``BaseSearch``). Otherwise, if
         ``child.depth < max_depth``, append it to the right of ``frontier``.
    - When no expandable node remains, stop with ``STOP_FRONTIER_EMPTY``.

    Because children are checked as soon as they are generated, the first
    solution found is guaranteed to be the shallowest one.
    """

    name = "bfs"

    def search(self, tree: Tree, expand: ExpandFn, is_solution: GoalFn) -> SearchResult:
        raise NotImplementedError("Day 2 — Module 03 (Lun Rathana): implement BFS.search")
