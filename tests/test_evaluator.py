import json
from pathlib import Path

import pytest

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
DATASETS = {
    "mathematics.json": "mathematics",
    "logical_reasoning.json": "logical_reasoning",
    "game_of_24.json": "game_of_24",
}


@pytest.mark.parametrize("filename,problem_type", DATASETS.items())
def test_dataset_loads_and_has_required_fields(filename, problem_type):
    problems = json.loads((DATA_DIR / filename).read_text(encoding="utf-8"))
    assert len(problems) >= 10
    ids = [problem["id"] for problem in problems]
    assert len(ids) == len(set(ids))
    for problem in problems:
        assert problem["type"] == problem_type
        assert problem["id"].strip()
        assert problem["problem"].strip()
        assert str(problem["answer"]).strip()
    if problem_type == "game_of_24":
        for problem in problems:
            assert len(problem["numbers"]) == 4


@pytest.mark.skip(reason="Day 2 — Module 04 (Thean): implement validate_answer")
def test_validate_answer_handles_all_types():
    from src.evaluator import validate_answer

    assert validate_answer({"type": "mathematics", "answer": "43"}, "43") is True
    assert validate_answer({"type": "logical_reasoning", "answer": "Yes"}, "yes") is True
    assert (
        validate_answer(
            {"type": "game_of_24", "numbers": [2, 3, 4, 5], "answer": "24"},
            "((5 - 2) + 3) * 4",
        )
        is True
    )


@pytest.mark.skip(reason="Day 2 — Module 04 (Thean): implement summarize")
def test_summarize_metrics():
    from src.metrics import summarize

    result = summarize("direct", [])
    assert result.accuracy == 0.0
    assert result.total == 0
