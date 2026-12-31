"""Verify the local environment before developing or running experiments.

Checks Python version, required packages, configuration, data files, and the
local Ollama server/model. Exits with code 0 when everything required is
ready, otherwise 1.

Usage:
    python scripts/check_environment.py
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.config import load_config  # noqa: E402
from src.llm_client import LLMError, OllamaClient  # noqa: E402

REQUIRED_PACKAGES = ("streamlit", "requests", "pytest")
REQUIRED_PATHS = (
    "app.py",
    "configs/search_config.json",
    "data/mathematics.json",
    "data/logical_reasoning.json",
    "data/game_of_24.json",
)


def _status(ok: bool, label: str, detail: str = "") -> bool:
    mark = "OK  " if ok else "FAIL"
    suffix = f" - {detail}" if detail else ""
    print(f"[{mark}] {label}{suffix}")
    return ok


def main() -> int:
    print("Random Tree Search - environment check")
    ok = True

    version = ".".join(str(part) for part in sys.version_info[:3])
    py_ok = sys.version_info >= (3, 10)
    if not _status(py_ok, "Python 3.10+", f"found {version}"):
        ok = False

    for package in REQUIRED_PACKAGES:
        found = importlib.util.find_spec(package) is not None
        if not _status(found, f"package: {package}"):
            ok = False

    try:
        config = load_config()
    except Exception as exc:  # noqa: BLE001 - report any config loading failure
        _status(False, "config: configs/search_config.json", str(exc))
        return 1
    _status(
        True,
        "config",
        f"model={config.model}, depth={config.max_depth}, "
        f"branching={config.branching_factor}, max_nodes={config.max_nodes}, "
        f"full_tree_nodes={config.max_tree_nodes}",
    )

    for relative_path in REQUIRED_PATHS:
        if not _status((ROOT / relative_path).exists(), f"file: {relative_path}"):
            ok = False

    llm = OllamaClient(
        model=config.model,
        base_url=config.base_url,
        timeout=min(config.request_timeout, 15),
    )
    if not llm.is_available():
        ok = False
        _status(
            False,
            "Ollama server",
            f"not reachable at {config.base_url}; start it with: ollama serve",
        )
    else:
        _status(True, "Ollama server", config.base_url)
        try:
            models = llm.list_models()
        except LLMError as exc:
            ok = False
            _status(False, "Ollama models", str(exc))
        else:
            _status(True, "Ollama models", ", ".join(models) if models else "none installed")
            if config.model in models:
                _status(True, "configured model", config.model)
            else:
                _status(False, "configured model", f"run: ollama pull {config.model}")

    print("Environment ready." if ok else "Environment has missing items - fix the items above.")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
