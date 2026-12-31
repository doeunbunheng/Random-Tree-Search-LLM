"""Search-tree data structures (Module 02 — Choub Botumraksa).

Day 1 contract: the fields of ``TreeNode`` and the public methods of ``Tree``
are frozen so that Module 01 (LLM/pipeline), Module 03 (search), and Module 05
(visualization) can be developed in parallel. Module 02 owns this file and may
extend it without breaking these signatures.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Iterator

STATUS_OPEN = "open"
STATUS_EXPANDED = "expanded"
STATUS_SOLUTION = "solution"
STATUS_DEAD_END = "dead_end"


@dataclass
class TreeNode:
    """One reasoning state in the search tree.

    Frozen contract:

    - ``id``: unique node identifier within a tree (e.g. ``"n0"``, ``"n1"``).
    - ``state``: text shown to the LLM and the user (partial solution).
    - ``parent_id``: parent node id, or ``None`` for the root.
    - ``depth``: distance from the root (root has depth 0).
    - ``children``: child node ids in creation order.
    - ``status``: one of ``open``, ``expanded``, ``solution``, ``dead_end``.
    - ``score``: optional numeric score from an evaluator or heuristic.
    - ``metadata``: free-form extra data (prompt, raw response, ...).
    """

    id: str
    state: str
    parent_id: str | None = None
    depth: int = 0
    children: list[str] = field(default_factory=list)
    status: str = STATUS_OPEN
    score: float | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


class Tree:
    """Container for ``TreeNode`` objects with parent/child links and path helpers.

    Owned by Module 02. The pipeline, search algorithms, and visualization
    rely only on the public methods below.
    """

    def __init__(self, root_state: str, root_id: str = "n0") -> None:
        self._nodes: dict[str, TreeNode] = {
            root_id: TreeNode(id=root_id, state=root_state, parent_id=None, depth=0)
        }
        self._root_id = root_id
        self._next_index = 1

    @property
    def root_id(self) -> str:
        return self._root_id

    @property
    def root(self) -> TreeNode:
        return self._nodes[self._root_id]

    def __len__(self) -> int:
        return len(self._nodes)

    def __iter__(self) -> Iterator[TreeNode]:
        return iter(self._nodes.values())

    def __contains__(self, node_id: object) -> bool:
        return node_id in self._nodes

    def get(self, node_id: str) -> TreeNode:
        """Return the node with ``node_id``; raise ``KeyError`` if it does not exist."""
        return self._nodes[node_id]

    def _new_id(self) -> str:
        while f"n{self._next_index}" in self._nodes:
            self._next_index += 1
        node_id = f"n{self._next_index}"
        self._next_index += 1
        return node_id

    def add_node(
        self,
        state: str,
        parent_id: str,
        *,
        metadata: dict[str, Any] | None = None,
        status: str = STATUS_OPEN,
    ) -> TreeNode:
        """Create a child of ``parent_id``, attach it, and return the new node."""
        parent = self._nodes[parent_id]
        node = TreeNode(
            id=self._new_id(),
            state=state,
            parent_id=parent_id,
            depth=parent.depth + 1,
            status=status,
            metadata=dict(metadata or {}),
        )
        self._nodes[node.id] = node
        parent.children.append(node.id)
        return node

    def children(self, node_id: str) -> list[TreeNode]:
        """Return the child nodes of ``node_id`` in creation order."""
        return [self._nodes[child_id] for child_id in self._nodes[node_id].children]

    def path(self, node_id: str) -> list[TreeNode]:
        """Return nodes from the root to ``node_id`` (inclusive) via parent links."""
        nodes: list[TreeNode] = []
        current: str | None = node_id
        while current is not None:
            node = self._nodes[current]
            nodes.append(node)
            current = node.parent_id
        nodes.reverse()
        return nodes

    def path_states(self, node_id: str) -> list[str]:
        """Return the state text of every node from the root to ``node_id``."""
        return [node.state for node in self.path(node_id)]

    def to_dict(self) -> dict[str, Any]:
        """Serializable snapshot for notebooks, JSON exports, and debugging."""
        return {
            "root_id": self._root_id,
            "nodes": [asdict(node) for node in self._nodes.values()],
        }
