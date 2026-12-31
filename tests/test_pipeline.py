import pytest

from src.config import SearchConfig
from src.llm_client import MockLLMClient
from src.pipeline import Pipeline, ProblemResult


def test_problem_result_defaults():
    result = ProblemResult(method="direct", problem="2 + 2")
    assert result.solved is False
    assert result.answer is None
    assert result.llm_calls == 0


def test_pipeline_unknown_method_raises():
    pipeline = Pipeline(MockLLMClient(), SearchConfig())
    with pytest.raises(ValueError):
        pipeline.solve({"problem": "2 + 2"}, method="astar")


@pytest.mark.skip(reason="Day 2 — Module 01: implement direct baseline")
def test_solve_direct_returns_result():
    pipeline = Pipeline(MockLLMClient(responses=["Final answer: 4"]), SearchConfig())
    result = pipeline.solve({"id": "p1", "problem": "2 + 2"}, method="direct")
    assert result.method == "direct"
    assert result.answer == "4"


@pytest.mark.skip(reason="Day 3 — Module 01: implement search pipeline")
def test_solve_with_search_dispatch():
    pipeline = Pipeline(MockLLMClient(), SearchConfig())
    result = pipeline.solve({"id": "p1", "problem": "2 + 2"}, method="random")
    assert result.method == "random"
