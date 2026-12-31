import pytest

from src.tree import STATUS_OPEN, Tree, TreeNode


def test_tree_node_defaults():
    node = TreeNode(id="n0", state="root")
    assert node.parent_id is None
    assert node.depth == 0
    assert node.children == []
    assert node.status == STATUS_OPEN
    assert node.score is None
    assert node.metadata == {}


def test_tree_add_node_links_parent_and_child():
    tree = Tree("root")
    parent = tree.root
    child = tree.add_node("step 1", tree.root_id, metadata={"source": "llm"})
    assert len(tree) == 2
    assert child.id == "n1"
    assert child.parent_id == parent.id
    assert child.depth == 1
    assert parent.children == ["n1"]
    assert tree.children(tree.root_id) == [child]
    assert child.metadata == {"source": "llm"}
    assert list(tree) == [parent, child]


def test_tree_path_and_path_states():
    tree = Tree("root")
    a = tree.add_node("a", tree.root_id)
    b = tree.add_node("b", a.id)
    assert [node.id for node in tree.path(b.id)] == ["n0", "n1", "n2"]
    assert tree.path_states(b.id) == ["root", "a", "b"]
    assert tree.path(tree.root_id) == [tree.root]


def test_tree_get_and_errors():
    tree = Tree("root")
    assert tree.root_id == "n0"
    assert tree.get("n0").state == "root"
    with pytest.raises(KeyError):
        tree.get("missing")
    with pytest.raises(KeyError):
        tree.add_node("orphan", "missing")


def test_tree_to_dict():
    tree = Tree("root")
    tree.add_node("child", tree.root_id)
    data = tree.to_dict()
    assert data["root_id"] == "n0"
    assert len(data["nodes"]) == 2
    assert data["nodes"][1]["state"] == "child"


@pytest.mark.skip(reason="Day 2 — Module 02 (Choub Botumraksa): implement expand_node")
def test_expand_node_attaches_candidates():
    from src.tree_generator import expand_node
    from src.tree import STATUS_EXPANDED

    tree = Tree("root")
    children = expand_node(tree, tree.root_id, ["step a", "step b"])
    assert [child.state for child in children] == ["step a", "step b"]
    assert tree.root.status == STATUS_EXPANDED
    assert tree.root.children == [child.id for child in children]
    assert all(child.depth == 1 for child in children)


@pytest.mark.skip(reason="Day 2 — Module 02 (Choub Botumraksa): implement generate_random_tree")
def test_generate_random_tree_respects_depth_branching_and_seed():
    from src.tree_generator import generate_random_tree

    tree = generate_random_tree(max_depth=3, branching_factor=2, seed=7)
    same = generate_random_tree(max_depth=3, branching_factor=2, seed=7)
    assert tree.to_dict() == same.to_dict()
    for node in tree:
        assert node.depth <= 3
        assert len(node.children) <= 2
