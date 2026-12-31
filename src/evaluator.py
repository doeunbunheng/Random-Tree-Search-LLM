"""Answer validation (Module 04 — Thean — Day 2).

Day 1 contract: a single entry point, ``validate_answer(problem, answer)``,
returns True only when ``answer`` correctly solves ``problem`` and never
raises for malformed candidate answers (return False instead).
"""

from __future__ import annotations

from typing import Any


def validate_answer(problem: dict[str, Any], answer: str) -> bool:
    """Check whether ``answer`` solves ``problem``.

    Dispatches on ``problem["type"]``:

    - ``"mathematics"``: compare the numeric value in ``answer`` with
      ``problem["answer"]`` within a small tolerance.
    - ``"logical_reasoning"``: compare the normalized text (trimmed,
      case-insensitive, punctuation-trimmed) with ``problem["answer"]``.
    - ``"game_of_24"``: evaluate the candidate arithmetic expression and
      check that it uses each number in ``problem["numbers"]`` exactly once
      and equals 24 (``problem["answer"]``).

    Day 2 — Module 04 (Thean).
    """
    raise NotImplementedError(
        "Day 2 — Module 04 (Thean): implement validate_answer"
    )
