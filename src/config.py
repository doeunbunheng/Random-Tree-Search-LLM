"""Shared configuration for the Random Tree Search project.

Owned by Module 01 (DOEUN BUNHENG). All modules import ``SearchConfig`` and
``load_config`` from here so every experiment uses the same settings.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

DEFAULT_CONFIG_PATH = Path(__file__).resolve().parents[1] / "configs" / "search_config.json"


@dataclass(frozen=True)
class SearchConfig:
    """Settings shared by the LLM client, search engine, and evaluator.

    Frozen contract — do not rename fields without team agreement:

    - ``model``: Ollama model name.
    - ``base_url``: Ollama server URL.
    - ``temperature``: Sampling temperature in ``[0.0, 2.0]``.
    - ``max_depth``: Maximum tree depth below the root (root has depth 0).
    - ``branching_factor``: Candidate steps requested per node expansion.
    - ``max_nodes``: Maximum nodes allowed in the tree, including the root.
    - ``max_llm_calls``: Maximum LLM requests allowed per run.
    - ``seed``: Random seed for reproducible runs.
    - ``request_timeout``: HTTP timeout in seconds for one LLM request.
    """

    model: str = "qwen2.5:3b"
    base_url: str = "http://localhost:11434"
    temperature: float = 0.7
    max_depth: int = 3
    branching_factor: int = 3
    max_nodes: int = 40
    max_llm_calls: int = 40
    seed: int = 42
    request_timeout: int = 120

    @property
    def max_tree_nodes(self) -> int:
        """Number of nodes in a full tree with ``max_depth`` and ``branching_factor``."""
        if self.branching_factor <= 1:
            return self.max_depth + 1
        return (self.branching_factor ** (self.max_depth + 1) - 1) // (self.branching_factor - 1)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def load_config(path: str | Path | None = None) -> SearchConfig:
    """Load and validate ``SearchConfig`` from JSON.

    Defaults to ``configs/search_config.json`` at the repository root.
    """
    config_path = Path(path) if path is not None else DEFAULT_CONFIG_PATH
    if not config_path.exists():
        raise FileNotFoundError(f"Config file not found: {config_path}")
    raw = json.loads(config_path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError("Config file must contain a JSON object")
    config = SearchConfig(**raw)

    errors: list[str] = []
    if not config.model.strip():
        errors.append("model must not be empty")
    if not config.base_url.strip():
        errors.append("base_url must not be empty")
    if not 0.0 <= config.temperature <= 2.0:
        errors.append("temperature must be between 0.0 and 2.0")
    if config.max_depth < 1:
        errors.append("max_depth must be >= 1")
    if config.branching_factor < 1:
        errors.append("branching_factor must be >= 1")
    if config.max_nodes < 1:
        errors.append("max_nodes must be >= 1")
    if config.max_llm_calls < 1:
        errors.append("max_llm_calls must be >= 1")
    if config.request_timeout <= 0:
        errors.append("request_timeout must be > 0")
    if errors:
        raise ValueError("Invalid search config: " + "; ".join(errors))
    return config
