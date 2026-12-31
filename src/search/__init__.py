"""Search engine package (Module 03 — Lun Rathana).

Public interface used by the pipeline:

- ``get_search(name, config)`` returns a ``BaseSearch`` instance.
- ``ALGORITHMS`` lists the supported algorithm keys.
"""

from __future__ import annotations

from typing import Any

from src.config import SearchConfig
from src.search.base import (
    STOP_BUDGET_EXHAUSTED,
    STOP_FRONTIER_EMPTY,
    STOP_SOLUTION_FOUND,
    BaseSearch,
    ExpandFn,
    GoalFn,
    SearchResult,
)
from src.search.bfs import BFS
from src.search.dfs import DFS
from src.search.random_search import RandomSearch

ALGORITHMS: tuple[str, ...] = ("random", "bfs", "dfs")

_REGISTRY: dict[str, type[BaseSearch]] = {
    "random": RandomSearch,
    "bfs": BFS,
    "dfs": DFS,
}


def get_search(
    name: str,
    config: SearchConfig | None = None,
    **overrides: Any,
) -> BaseSearch:
    """Return a search instance for ``name`` (``random`` | ``bfs`` | ``dfs``).

    When ``config`` is given, its depth/budget/seed values are used and
    ``overrides`` replace individual parameters.
    """
    key = name.strip().lower()
    if key not in _REGISTRY:
        raise ValueError(
            f"Unknown search algorithm {name!r}. Expected one of: {', '.join(ALGORITHMS)}"
        )
    cls = _REGISTRY[key]
    if config is not None:
        params: dict[str, Any] = {
            "max_depth": config.max_depth,
            "max_nodes": config.max_nodes,
            "max_llm_calls": config.max_llm_calls,
            "seed": config.seed,
        }
        params.update(overrides)
        return cls(**params)
    return cls(**overrides)


__all__ = [
    "ALGORITHMS",
    "BFS",
    "BaseSearch",
    "DFS",
    "ExpandFn",
    "GoalFn",
    "RandomSearch",
    "STOP_BUDGET_EXHAUSTED",
    "STOP_FRONTIER_EMPTY",
    "STOP_SOLUTION_FOUND",
    "SearchResult",
    "get_search",
]
