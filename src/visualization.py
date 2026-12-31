"""Tree and results visualization helpers (Module 05 — Leng Vicheka).

Day 1 version: converts a ``Tree`` into a Mermaid flowchart string for the
Streamlit prototype (``st.mermaid_chart``). Later days add visited-branch and
results-chart helpers.
"""

from __future__ import annotations

import re
from typing import Iterable

from src.tree import Tree

_UNSAFE_ID_RE = re.compile(r"[^A-Za-z0-9_]")


def _mermaid_id(node_id: str) -> str:
    safe = _UNSAFE_ID_RE.sub("_", node_id)
    if not safe or safe[0].isdigit():
        safe = f"n_{safe}"
    return safe


def _label(text: str, max_chars: int) -> str:
    single_line = " ".join(str(text).split())
    if len(single_line) > max_chars:
        single_line = single_line[: max_chars - 3].rstrip() + "..."
    return (
        single_line.replace("\\", "/")
        .replace('"', "'")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def tree_to_mermaid(
    tree: Tree,
    *,
    visited_ids: Iterable[str] | None = None,
    solution_path: Iterable[str] | None = None,
    max_label_chars: int = 42,
) -> str:
    """Return a Mermaid ``graph TD`` definition for ``tree``.

    Node styles:

    - ``root``: slate — the tree root.
    - ``open``: white — not visited.
    - ``visited``: blue — id in ``visited_ids``.
    - ``solution``: green — id in ``solution_path`` (takes precedence).
    """
    visited = set(visited_ids or ())
    solution = set(solution_path or ())

    lines: list[str] = ["graph TD"]
    class_lines: list[str] = []

    for node in tree:
        mermaid_id = _mermaid_id(node.id)
        lines.append(f'    {mermaid_id}["{_label(node.state, max_label_chars)}"]')
        if node.id in solution:
            style = "solution"
        elif node.id in visited:
            style = "visited"
        elif node.parent_id is None:
            style = "root"
        else:
            style = "open"
        class_lines.append(f"    class {mermaid_id} {style}")

    for node in tree:
        parent = _mermaid_id(node.id)
        for child_id in node.children:
            lines.append(f"    {parent} --> {_mermaid_id(child_id)}")

    lines.extend(class_lines)
    lines.extend(
        [
            "    classDef root fill:#f1f5f9,stroke:#64748b,color:#0f172a",
            "    classDef open fill:#ffffff,stroke:#cbd5e1,color:#334155",
            "    classDef visited fill:#dbeafe,stroke:#2563eb,color:#1e3a8a",
            "    classDef solution fill:#dcfce7,stroke:#16a34a,color:#14532d,stroke-width:2px",
        ]
    )
    return "\n".join(lines)
