"""Shared contract for the search engine (Module 03 — Lun Rathana).

Frozen Day-1 interface: every algorithm implements ``BaseSearch.search`` and
returns a ``SearchResult``. The pipeline supplies the two callbacks:

- ``expand(node)``: asks the LLM for candidate next steps, attaches them to the
  tree as children (via ``expand_node``), and returns the new child nodes.
  Each call counts as one LLM call.
- ``is_solution(node)``: validates whether the node's full path is a complete
  correct answer. The search engine controls when this is called.
"""

from __future__ import annotations

import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Callable

from src.config import SearchConfig
from src.tree import STATUS_SOLUTION, Tree, TreeNode

STOP_SOLUTION_FOUND = "solution_found"
STOP_BUDGET_EXHAUSTED = "budget_exhausted"
STOP_FRONTIER_EMPTY = "frontier_empty"

ExpandFn = Callable[[TreeNode], list[TreeNode]]
GoalFn = Callable[[TreeNode], bool]


@dataclass
class SearchResult:
    """Outcome of one search run.

    - ``algorithm``: ``"random"``, ``"bfs"``, or ``"dfs"``.
    - ``solved``: whether a valid solution was found.
    - ``solution_node_id``: id of the solution node, if solved.
    - ``solution_path``: node ids from the root to the solution (inclusive).
    - ``visit_order``: node ids in the order the algorithm processed them;
      the solution node id is appended last when solved.
    - ``nodes_total``: nodes in the tree when the search stopped, including
      the root (compare with ``max_nodes``).
    - ``nodes_expanded``: nodes passed to ``expand``.
    - ``llm_calls``: ``expand`` calls made (one per expansion).
    - ``elapsed_seconds``: wall-clock duration of ``search``.
    - ``stop_reason``: one of the ``STOP_*`` constants.
    """

    algorithm: str
    solved: bool = False
    solution_node_id: str | None = None
    solution_path: list[str] = field(default_factory=list)
    visit_order: list[str] = field(default_factory=list)
    nodes_total: int = 0
    nodes_expanded: int = 0
    llm_calls: int = 0
    elapsed_seconds: float = 0.0
    stop_reason: str = STOP_FRONTIER_EMPTY


class BaseSearch(ABC):
    """Base class for all search algorithms.

    Shared rules (frozen contract):

    - Start from ``tree.root`` and use the same ``Tree`` instance throughout.
    - Before each expansion, stop with ``budget_exhausted`` if
      ``len(tree) >= max_nodes`` or ``llm_calls >= max_llm_calls``.
    - Never expand a node whose ``depth >= max_depth``.
    - After ``expand(node)`` returns children, call ``is_solution(child)`` on
      every new child. If one is a solution: set its status to
      ``STATUS_SOLUTION``, append its id to ``visit_order``, and return a
      solved ``SearchResult`` whose ``solution_path`` is ``tree.path(child.id)``
      mapped to node ids.
    - Append every expanded node id to ``visit_order`` and increment
      ``llm_calls`` / ``nodes_expanded`` once per ``expand`` call.
    - Stop with ``frontier_empty`` when no expandable node remains (or all
      remaining nodes are at ``max_depth``).
    """

    name: str = "base"

    def __init__(
        self,
        *,
        max_depth: int = 3,
        max_nodes: int = 40,
        max_llm_calls: int = 40,
        seed: int | None = None,
    ) -> None:
        self.max_depth = max_depth
        self.max_nodes = max_nodes
        self.max_llm_calls = max_llm_calls
        self.seed = seed

    @classmethod
    def from_config(cls, config: SearchConfig, **overrides: object) -> "BaseSearch":
        """Build a search instance from the shared ``SearchConfig``."""
        params: dict[str, object] = {
            "max_depth": config.max_depth,
            "max_nodes": config.max_nodes,
            "max_llm_calls": config.max_llm_calls,
            "seed": config.seed,
        }
        params.update(overrides)
        return cls(**params)  # type: ignore[arg-type]

    @abstractmethod
    def search(self, tree: Tree, expand: ExpandFn, is_solution: GoalFn) -> SearchResult:
        """Explore ``tree`` from its root and return a ``SearchResult``."""
        raise NotImplementedError


def solution_result(
    algorithm: str,
    tree: Tree,
    node: TreeNode,
    visit_order: list[str],
    *,
    nodes_expanded: int,
    llm_calls: int,
    started_at: float,
    stop_reason: str,
) -> SearchResult:
    """Helper for subclasses: mark ``node`` as solved and build the result."""
    node.status = STATUS_SOLUTION
    visit_order.append(node.id)
    return SearchResult(
        algorithm=algorithm,
        solved=True,
        solution_node_id=node.id,
        solution_path=[n.id for n in tree.path(node.id)],
        visit_order=list(visit_order),
        nodes_total=len(tree),
        nodes_expanded=nodes_expanded,
        llm_calls=llm_calls,
        elapsed_seconds=time.perf_counter() - started_at,
        stop_reason=stop_reason,
    )
