"""Tree generation and node expansion (Module 02 — Choub Botumraksa — Day 2).

The functions below are Day-1 skeletons. Their signatures are the frozen
contract; Module 02 implements them on ``feature/tree-generation``.
"""

from __future__ import annotations

from typing import Any, Callable, Sequence

from src.tree import Tree, TreeNode


def expand_node(
    tree: Tree,
    node_id: str,
    candidates: Sequence[str],
    *,
    metadata: Sequence[dict[str, Any]] | None = None,
) -> list[TreeNode]:
    """Attach LLM-generated candidate steps as children of ``node_id``.

    Contract:

    - Creates one child per candidate with ``Tree.add_node`` (same order).
    - Uses the matching ``metadata`` entry for each child when supplied.
    - Marks the expanded node's status as ``STATUS_EXPANDED``.
    - Returns the created children in order.

    Day 2 — Module 02 (Choub Botumraksa).
    """
    raise NotImplementedError(
        "Day 2 — Module 02 (Choub Botumraksa): implement expand_node"
    )


def generate_random_tree(
    max_depth: int = 3,
    branching_factor: int = 3,
    *,
    seed: int | None = None,
    state_factory: Callable[[int, int], str] | None = None,
) -> Tree:
    """Generate a random tree without an LLM for search tests and demos.

    Contract:

    - Root has depth 0; every node at ``depth < max_depth`` gets a random
      number of children in ``[0, branching_factor]``.
    - Same ``seed`` produces the same tree.
    - Node labels come from ``state_factory(depth, node_index)`` when given,
      otherwise a default deterministic label.
    - No node has depth greater than ``max_depth``.

    Day 2 — Module 02 (Choub Botumraksa).
    """
    raise NotImplementedError(
        "Day 2 — Module 02 (Choub Botumraksa): implement generate_random_tree"
    )
