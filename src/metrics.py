"""Evaluation metrics and aggregation (Module 04 — Thean — Day 2)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Sequence


@dataclass
class MetricSummary:
    """Aggregated metrics for one method over a set of problems."""

    method: str
    total: int
    solved: int
    accuracy: float
    avg_time_seconds: float
    avg_nodes: float
    avg_llm_calls: float


def summarize(method: str, results: Sequence[Any]) -> MetricSummary:
    """Aggregate ``ProblemResult``-like records for one method.

    Each record exposes ``solved``, ``elapsed_seconds``, ``nodes_total``, and
    ``llm_calls``. Returns zero-valued averages when ``results`` is empty.

    Day 2 — Module 04 (Thean).
    """
    raise NotImplementedError(
        "Day 2 — Module 04 (Thean): implement summarize"
    )
