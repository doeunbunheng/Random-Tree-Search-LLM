from src.tree import STATUS_SOLUTION, Tree
from src.visualization import tree_to_mermaid


def _sample_tree() -> Tree:
    tree = Tree("2, 3, 4, 5")
    n1 = tree.add_node("(5 - 2)", tree.root_id)
    n2 = tree.add_node("((5 - 2) + 3)", n1.id)
    solution = tree.add_node("((5 - 2) + 3) x 4", n2.id)
    solution.status = STATUS_SOLUTION
    return tree


def test_tree_to_mermaid_contains_nodes_edges_and_styles():
    tree = _sample_tree()
    diagram = tree_to_mermaid(
        tree,
        visited_ids=["n0", "n1", "n2", "n3"],
        solution_path=["n0", "n1", "n2", "n3"],
    )
    assert diagram.startswith("graph TD")
    assert 'n0["2, 3, 4, 5"]' in diagram
    assert "n0 --> n1" in diagram
    assert "n1 --> n2" in diagram
    assert "n2 --> n3" in diagram
    assert "class n0 solution" in diagram
    assert "classDef solution" in diagram
    assert "classDef visited" in diagram


def test_tree_to_mermaid_defaults():
    diagram = tree_to_mermaid(_sample_tree())
    assert "class n0 root" in diagram
    assert "class n1 open" in diagram
    assert "class n2 open" in diagram


def test_tree_to_mermaid_marks_visited_only():
    diagram = tree_to_mermaid(_sample_tree(), visited_ids=["n1"])
    assert "class n1 visited" in diagram
    assert "class n0 root" in diagram
