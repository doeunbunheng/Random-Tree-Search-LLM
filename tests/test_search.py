import pytest

from src.config import SearchConfig
from src.search import ALGORITHMS, BaseSearch, get_search


def test_registry_returns_each_algorithm():
    for name in ALGORITHMS:
        search = get_search(name)
        assert isinstance(search, BaseSearch)
        assert search.name == name


def test_get_search_uses_config_and_overrides():
    config = SearchConfig(max_depth=2, branching_factor=2, max_nodes=7, max_llm_calls=5, seed=7)
    search = get_search("bfs", config)
    assert search.max_depth == 2
    assert search.max_nodes == 7
    assert search.max_llm_calls == 5
    assert search.seed == 7

    overridden = get_search("dfs", config, max_nodes=3)
    assert overridden.max_nodes == 3
    assert overridden.max_depth == 2


def test_get_search_unknown_name():
    with pytest.raises(ValueError):
        get_search("astar")


@pytest.mark.skip(reason="Day 2 — Module 03 (Lun Rathana): implement search algorithms")
def test_all_algorithms_find_solution_on_small_tree():
    for name in ALGORITHMS:
        from src.tree import Tree

        tree = Tree("start")
        search = get_search(name, max_depth=3, max_nodes=20, max_llm_calls=20, seed=1)

        def expand(node):
            if node.depth == 0:
                return [tree.add_node("a", node.id), tree.add_node("24", node.id)]
            if node.depth == 1 and node.state == "a":
                return [tree.add_node("24", node.id)]
            return []

        def is_solution(node):
            return node.state == "24"

        result = search.search(tree, expand, is_solution)
        assert result.solved
        assert result.solution_node_id is not None
        assert result.solution_path[0] == tree.root_id
        assert result.solution_path[-1] == result.solution_node_id
        assert result.visit_order[-1] == result.solution_node_id
        assert result.nodes_total == len(tree)


@pytest.mark.skip(reason="Day 2 — Module 03 (Lun Rathana): implement search algorithms")
def test_algorithms_respect_budget_and_depth():
    from src.tree import Tree

    for name in ALGORITHMS:
        tree = Tree("start")
        search = get_search(name, max_depth=2, max_nodes=3, max_llm_calls=1, seed=1)

        def expand(node):
            return [tree.add_node(f"step {node.depth + 1}", node.id)]

        result = search.search(tree, expand, lambda node: False)
        assert not result.solved
        assert result.nodes_total <= 3
        assert result.llm_calls <= 1
        assert max(node.depth for node in tree) <= 2
