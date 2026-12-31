import pytest

from src.config import SearchConfig, load_config


def test_load_default_config():
    config = load_config()
    assert config.model == "qwen2.5:3b"
    assert config.max_tree_nodes == 40


def test_max_tree_nodes_edge_cases():
    assert SearchConfig(max_depth=2, branching_factor=2).max_tree_nodes == 7
    assert SearchConfig(max_depth=3, branching_factor=1).max_tree_nodes == 4
    assert SearchConfig(max_depth=1, branching_factor=3).max_tree_nodes == 4


def test_load_config_rejects_invalid_values(tmp_path):
    path = tmp_path / "bad.json"
    path.write_text('{"max_depth": 0}', encoding="utf-8")
    with pytest.raises(ValueError, match="max_depth"):
        load_config(path)


def test_load_config_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_config(tmp_path / "missing.json")


def test_load_config_rejects_unknown_field(tmp_path):
    path = tmp_path / "unknown.json"
    path.write_text('{"max_dpeth": 3}', encoding="utf-8")
    with pytest.raises(TypeError):
        load_config(path)
