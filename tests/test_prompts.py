from src.prompts import (
    build_candidate_prompt,
    build_direct_prompt,
    parse_candidates,
    parse_final_answer,
)


def test_parse_candidates_numbered_list():
    text = "1. Add the numbers\n2. Subtract 2\n3. Multiply by 4\n"
    assert parse_candidates(text, 3) == ["Add the numbers", "Subtract 2", "Multiply by 4"]


def test_parse_candidates_bullets_dedupes_and_limits():
    text = "- Step A\n- Step A\n* Step B\n- Step C\n"
    assert parse_candidates(text, 2) == ["Step A", "Step B"]


def test_parse_candidates_fallback_plain_lines_and_code_fences():
    text = "```\nFirst idea\nSecond idea\n```"
    assert parse_candidates(text, 5) == ["First idea", "Second idea"]


def test_parse_candidates_empty():
    assert parse_candidates("", 3) == []
    assert parse_candidates("1. x", 0) == []


def test_parse_final_answer_markers():
    assert parse_final_answer("Reasoning...\nFinal answer: 43") == "43"
    assert parse_final_answer("**Final answer:** **24**") == "24"
    assert parse_final_answer("Final answer: B\nFinal answer: C") == "C"


def test_parse_final_answer_fallback_last_line():
    assert parse_final_answer("line one\nline two") == "line two"
    assert parse_final_answer("") == ""


def test_build_candidate_prompt_contains_context():
    prompt = build_candidate_prompt("Use 2, 3, 4, 5", ["2, 3, 4, 5", "(5 - 2)"], 3)
    assert "Problem: Use 2, 3, 4, 5" in prompt
    assert "1. 2, 3, 4, 5" in prompt
    assert "2. (5 - 2)" in prompt
    assert "3 different" in prompt


def test_build_candidate_prompt_without_history():
    prompt = build_candidate_prompt("What is 2 + 2?", [], 4)
    assert "Reasoning so far: none" in prompt


def test_build_direct_prompt():
    prompt = build_direct_prompt("What is 2 + 2?")
    assert "What is 2 + 2?" in prompt
    assert "Final answer:" in prompt


def test_parse_candidates_cleans_markdown_and_parenthesis_numbering():
    text = '1) **Combine 5 and 2**\n2) "Use 4 next"\n3) `Try division`\n'
    assert parse_candidates(text, 5) == ["Combine 5 and 2", "Use 4 next", "Try division"]


def test_parse_candidates_dedupes_case_insensitively():
    text = "1. Use 4 next\n2. use 4 next\n3. Try division\n"
    assert parse_candidates(text, 5) == ["Use 4 next", "Try division"]


def test_parse_candidates_ignores_blank_and_fenced_lines():
    text = "```text\n\n- First step\n\n```\n- Second step\n"
    assert parse_candidates(text, 5) == ["First step", "Second step"]


def test_parse_final_answer_handles_case_and_fullwidth_colon():
    assert parse_final_answer("Reasoning.\nFINAL ANSWER: 43") == "43"
    assert parse_final_answer("Reasoning.\nFinal answer\uFF1A 43") == "43"
    assert parse_final_answer("Final answer: `42`") == "42"
    assert parse_final_answer("Final answer: 'yes'") == "yes"
