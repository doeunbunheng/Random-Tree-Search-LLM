"""End-to-end orchestration (Module 01 — DOEUN BUNHENG).

Day 1 contract: ``ProblemResult`` is the shared record returned for every
method (Direct LLM, Random Search, BFS, DFS), and ``Pipeline.solve`` is the
single entry point the experiments and the UI call.

Implementation schedule:
- Day 2: ``solve_direct`` (baseline).
- Day 3: ``solve_with_search`` (LLM + tree + search + evaluator loop).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from src.config import SearchConfig
from src.llm_client import LLMClient

SEARCH_METHODS: tuple[str, ...] = ("random", "bfs", "dfs")


@dataclass
class ProblemResult:
    """One run of one method on one problem.

    ``nodes_total`` includes the root (1 for Direct LLM, which has no tree).
    ``method`` is ``"direct"``, ``"random"``, ``"bfs"``, or ``"dfs"``.
    """

    method: str
    problem: str
    problem_id: str | None = None
    solved: bool = False
    answer: str | None = None
    solution_path: list[str] = field(default_factory=list)
    visit_order: list[str] = field(default_factory=list)
    nodes_total: int = 0
    nodes_expanded: int = 0
    llm_calls: int = 0
    elapsed_seconds: float = 0.0
    stop_reason: str = ""


class Pipeline:
    """Runs one problem through Direct LLM or an LLM-guided tree search."""

    def __init__(self, llm: LLMClient, config: SearchConfig) -> None:
        self.llm = llm
        self.config = config

    def solve(self, problem: dict[str, Any], method: str = "random") -> ProblemResult:
        """Dispatch to the requested method: direct | random | bfs | dfs."""
        key = method.strip().lower()
        if key == "direct":
            return self.solve_direct(problem)
        if key in SEARCH_METHODS:
            return self.solve_with_search(problem, key)
        raise ValueError(
            f"Unknown method {method!r}. Expected 'direct' or one of: {', '.join(SEARCH_METHODS)}"
        )

    def solve_direct(self, problem: dict[str, Any]) -> ProblemResult:
        """Direct LLM baseline: one prompt, one answer, no tree.

        Day 2 — Module 01 (DOEUN BUNHENG): build the direct prompt, call the
        LLM once, parse the final answer, validate it with the evaluator, and
        return a ``ProblemResult`` with ``method="direct"`` and ``nodes_total=1``.
        """
        raise NotImplementedError(
            "Day 2 — Module 01 (DOEUN BUNHENG): implement Pipeline.solve_direct"
        )

    def solve_with_search(
        self, problem: dict[str, Any], algorithm: str = "random"
    ) -> ProblemResult:
        """Search a tree of LLM-generated reasoning steps with ``algorithm``.

        Day 3 — Module 01 (DOEUN BUNHENG), integrating Modules 02, 03, and 04:
        create the root ``Tree`` from the problem, get the search via
        ``get_search(algorithm, self.config)``, and pass callbacks:

        - expand(node): build the candidate prompt from the problem and
          ``tree.path_states(node.id)``, call the LLM once, parse candidates,
          and attach them with ``tree_generator.expand_node``.
        - is_solution(node): ``evaluator.validate_answer(problem, node.state)``.

        Copy the ``SearchResult`` fields into a ``ProblemResult``.
        """
        raise NotImplementedError(
            "Day 3 — Module 01 (DOEUN BUNHENG): implement Pipeline.solve_with_search"
        )
