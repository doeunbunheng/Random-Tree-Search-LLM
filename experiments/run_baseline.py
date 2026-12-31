"""Direct LLM baseline (Module 01 — DOEUN BUNHENG).

Day 1 smoke version: loads the first problem(s) of a dataset, sends one direct
prompt to Ollama, and prints the parsed answer and timing. The full baseline
(validation, metrics, multi-dataset runs) is completed on Day 2.

Usage:
    python experiments/run_baseline.py
    python experiments/run_baseline.py --dataset data/game_of_24.json --limit 1
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.config import load_config  # noqa: E402
from src.llm_client import LLMError, OllamaClient  # noqa: E402
from src.prompts import build_direct_prompt, parse_final_answer  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the Direct LLM baseline on a dataset.")
    parser.add_argument(
        "--dataset",
        default="data/mathematics.json",
        help="Path to a dataset JSON file (relative paths are resolved from the repo root).",
    )
    parser.add_argument("--limit", type=int, default=1, help="Number of problems to run.")
    parser.add_argument(
        "--config",
        default=str(ROOT / "configs" / "search_config.json"),
        help="Path to the search config JSON file.",
    )
    args = parser.parse_args()

    config = load_config(args.config)
    llm = OllamaClient(
        model=config.model,
        base_url=config.base_url,
        temperature=config.temperature,
        seed=config.seed,
        timeout=config.request_timeout,
    )
    if not llm.is_available():
        print(f"Error: Ollama is not reachable at {config.base_url}.")
        print("Start Ollama (ollama serve) and confirm the model is pulled (ollama list).")
        return 1

    dataset_path = Path(args.dataset)
    if not dataset_path.is_absolute():
        dataset_path = ROOT / dataset_path
    if not dataset_path.exists():
        print(f"Error: dataset not found: {dataset_path}")
        return 1

    problems = json.loads(dataset_path.read_text(encoding="utf-8"))
    if not problems:
        print(f"Error: dataset is empty: {dataset_path}")
        return 1

    print(f"Model: {config.model} | Dataset: {dataset_path.name} | Problems: {min(args.limit, len(problems))}")
    for problem in problems[: args.limit]:
        prompt = build_direct_prompt(problem["problem"])
        start = time.perf_counter()
        try:
            response = llm.generate(prompt, system="You are a careful reasoning assistant.")
        except LLMError as exc:
            print(f"[{problem['id']}] LLM error: {exc}")
            return 2
        elapsed = time.perf_counter() - start
        answer = parse_final_answer(response)
        print(f"\n[{problem['id']}] {problem['problem']}")
        print(f"  parsed answer : {answer}")
        print(f"  expected      : {problem['answer']}")
        print(f"  time          : {elapsed:.2f}s | llm_calls: {llm.call_count}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
