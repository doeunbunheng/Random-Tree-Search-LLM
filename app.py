"""LLM tree search — Day 1 interface prototype (Module 05 — Leng Vicheka).

This page renders fixed mock data only. The live LLM pipeline is connected on
Day 3; this Day 1 version validates the interface layout, inputs, tree
visualization, and solution display.

Run with:
    streamlit run app.py
"""

from __future__ import annotations

import streamlit as st

from src.tree import STATUS_SOLUTION, Tree
from src.visualization import tree_to_mermaid

st.set_page_config(
    page_title="LLM Tree Search",
    page_icon=":material/account_tree:",
    layout="wide",
)

ALGORITHMS = ["Random", "BFS", "DFS"]
EXAMPLE_PROBLEM = "Use 2, 3, 4 and 5 to obtain 24."
EXAMPLE_SOLUTION = "((5 - 2) + 3) x 4 = 24"
MOCK_VISITS = {
    "Random": ["n0", "n2", "n1", "n4", "n6"],
    "BFS": ["n0", "n1", "n2", "n3", "n4", "n5", "n6"],
    "DFS": ["n0", "n1", "n4", "n6"],
}
MOCK_SOLUTION_PATH = ["n0", "n1", "n4", "n6"]


def full_tree_size(depth: int, branching: int) -> int:
    """Number of nodes in a full tree with the given depth and branching factor."""
    if branching <= 1:
        return depth + 1
    return (branching ** (depth + 1) - 1) // (branching - 1)


def build_mock_tree() -> Tree:
    """Fixed Game of 24 example tree (node ids n0..n9)."""
    tree = Tree("2, 3, 4, 5")
    n1 = tree.add_node("(5 - 2)", tree.root_id)
    n2 = tree.add_node("(5 + 3)", tree.root_id)
    n3 = tree.add_node("(4 x 2)", tree.root_id)
    n4 = tree.add_node("((5 - 2) + 3)", n1.id)
    tree.add_node("((5 - 2) x 4)", n1.id)
    solution = tree.add_node("((5 - 2) + 3) x 4", n4.id)
    solution.status = STATUS_SOLUTION
    tree.add_node("((5 + 3) + 2)", n2.id)
    tree.add_node("((5 + 3) - 4)", n2.id)
    tree.add_node("((4 x 2) + 5)", n3.id)
    return tree


st.title("LLM tree search")
st.caption(
    "Interface prototype with mock data. The tree and solution below are "
    "illustrative, not a live LLM result."
)

st.session_state.setdefault(
    "mock_run",
    {"algorithm": "Random", "problem": EXAMPLE_PROBLEM, "max_depth": 3, "branching_factor": 3},
)

left, right = st.columns([1, 1.25], gap="large")

with left:
    with st.container(border=True):
        st.subheader("Search setup")
        problem = st.text_area(
            "Problem input",
            value=EXAMPLE_PROBLEM,
            height=90,
            key="problem_input",
        )
        algorithm = st.segmented_control(
            "Search algorithm",
            options=ALGORITHMS,
            default=st.session_state["mock_run"]["algorithm"],
            required=True,
            key="algorithm",
        )
        max_depth = st.number_input(
            "Max depth",
            min_value=1,
            max_value=6,
            value=3,
            step=1,
            key="max_depth",
        )
        branching = st.number_input(
            "Branching factor",
            min_value=1,
            max_value=5,
            value=3,
            step=1,
            key="branching_factor",
        )
        st.metric(
            "Maximum possible nodes in a full tree",
            full_tree_size(int(max_depth), int(branching)),
        )
        if st.button(
            "Run mock search",
            type="primary",
            icon=":material/play_arrow:",
            key="run_mock",
        ):
            st.session_state["mock_run"] = {
                "algorithm": algorithm,
                "problem": problem,
                "max_depth": int(max_depth),
                "branching_factor": int(branching),
            }

with right:
    with st.container(border=True):
        st.subheader("Search tree")
        run = st.session_state["mock_run"]
        run_algorithm = run["algorithm"]
        visited = MOCK_VISITS[run_algorithm]

        st.mermaid_chart(
            tree_to_mermaid(
                build_mock_tree(),
                visited_ids=visited,
                solution_path=MOCK_SOLUTION_PATH,
            )
        )
        st.caption(f"{run_algorithm} mock visit order: " + " -> ".join(visited))
        st.success(
            f"Example solution: {EXAMPLE_SOLUTION}",
            icon=":material/check_circle:",
        )
        st.caption("Mock run only. Live LLM search is connected on Day 3.")
