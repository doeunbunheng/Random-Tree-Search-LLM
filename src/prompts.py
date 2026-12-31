"""Prompt templates and response parsers (Module 01 — DOEUN BUNHENG).

Day 1 version: candidate-generation and direct-answer prompts plus parsers
for the expected response formats. Prompts may be tuned on Day 2-4 without
changing these function signatures.
"""

from __future__ import annotations

import re
from typing import Sequence

CANDIDATE_SYSTEM_PROMPT = (
    "You are a careful reasoning assistant. You propose possible next steps "
    "toward a solution without writing the full answer. "
    "Reply with a numbered list only, one candidate step per line."
)

DIRECT_SYSTEM_PROMPT = "You are a careful reasoning assistant. Show your reasoning and give a clear final answer."

_BULLET_RE = re.compile(r"^\s*(?:\d+\s*[\.\)\:]|[-*])\s+(.*\S)\s*$")
_FINAL_ANSWER_RE = re.compile(
    r"final\s*answer\s*[\*_`]*\s*[:\uFF1A]?\s*[\*_`]*\s*([^\n]+)",
    re.IGNORECASE,
)


def _clean(text: str) -> str:
    cleaned = text.strip()
    cleaned = cleaned.strip("`").strip()
    if len(cleaned) >= 2 and cleaned[0] == cleaned[-1] and cleaned[0] in {'"', "'"}:
        cleaned = cleaned[1:-1].strip()
    return cleaned.strip("* ").strip()


def build_candidate_prompt(problem: str, path: Sequence[str], n_candidates: int) -> str:
    """Build the prompt asking for ``n_candidates`` next reasoning steps.

    ``path`` is the list of state texts from the root to the current node.
    """
    if path:
        steps = "\n".join(f"{index + 1}. {step}" for index, step in enumerate(path))
        history = f"Reasoning so far:\n{steps}"
    else:
        history = "Reasoning so far: none (this is the first step)."
    return "\n\n".join(
        [
            history,
            f"Problem: {problem}",
            f"Propose {n_candidates} different plausible next steps toward the solution. "
            "Keep each step short and concrete. Return only the numbered list.",
        ]
    )


def build_direct_prompt(problem: str) -> str:
    """Build the prompt used by the Direct LLM baseline."""
    return (
        f"Problem: {problem}\n\n"
        "Solve the problem step by step. End your response with a final line in the form:\n"
        "Final answer: <answer>"
    )


def parse_candidates(text: str, max_candidates: int) -> list[str]:
    """Extract up to ``max_candidates`` candidate steps from an LLM response.

    Recognises numbered lines (``1. ...``, ``1) ...``) and bullet lines;
    falls back to plain non-empty lines when no bullets are present.
    Removes duplicates and code fences, preserving order.
    """
    if max_candidates <= 0 or not text:
        return []
    candidates: list[str] = []
    seen: set[str] = set()
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("```"):
            continue
        match = _BULLET_RE.match(line)
        candidate = _clean(match.group(1) if match else line)
        if not candidate:
            continue
        key = candidate.casefold()
        if key in seen:
            continue
        seen.add(key)
        candidates.append(candidate)
        if len(candidates) >= max_candidates:
            break
    return candidates


def parse_final_answer(text: str) -> str:
    """Extract the text after the last ``Final answer:`` marker.

    Falls back to the last non-empty line when no marker is present.
    """
    if not text:
        return ""
    matches = list(_FINAL_ANSWER_RE.finditer(text))
    if matches:
        return _clean(matches[-1].group(1))
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return _clean(lines[-1]) if lines else ""
