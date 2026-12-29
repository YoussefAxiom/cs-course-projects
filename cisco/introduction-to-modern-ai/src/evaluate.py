#!/usr/bin/env python3
"""Measure the rules against the hand-written labels.

    python3 src/evaluate.py

Prints accuracy, a per-category breakdown, and every failure with the rule that
fired. The project's acceptance line is 80% accuracy and three explained
failures; the run fails if either is not met.
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from classify import CATEGORIES, RULES, classify

ACCEPTANCE = 0.80
EXPLAINED_FAILURES = 3


def explain_failure(failure: dict) -> str:
    """Say why a message went the wrong way, in the terms the rules are written in."""
    if failure["rule"] == "R6":
        return (f"the message is {failure['label']}, but none of the four keyword rules matched it, "
                f"so it fell through to 'other'")
    return (f"the message is {failure['label']}, but rule {failure['rule']} matched a word that "
            f"belongs to {failure['predicted']}, and the rules are ordered, so it decided")


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def evaluate(messages: list[dict]) -> dict:
    results = []
    for message in messages:
        predicted, rule = classify(message["text"])
        results.append({
            "id": message["id"],
            "label": message["label"],
            "predicted": predicted,
            "rule": rule,
            "ok": predicted == message["label"],
        })
    correct = sum(1 for result in results if result["ok"])
    per_category = {}
    for category in CATEGORIES:
        rows = [result for result in results if result["label"] == category]
        if rows:
            per_category[category] = {
                "n": len(rows),
                "correct": sum(1 for result in rows if result["ok"]),
            }
    return {
        "results": results,
        "accuracy": correct / len(results) if results else 0.0,
        "correct": correct,
        "total": len(results),
        "per_category": per_category,
        "failures": [result for result in results if not result["ok"]],
    }


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description="Evaluate the rule classifier.")
    parser.add_argument("--messages", type=Path, default=root / "data" / "messages.json")
    args = parser.parse_args()

    result = evaluate(load(args.messages)["messages"])
    print(f"rules: {len(RULES)} (budget 6)   messages: {result['total']}")
    print(f"accuracy: {result['correct']}/{result['total']} = {result['accuracy']:.1%}   acceptance {ACCEPTANCE:.0%}")
    print()
    print(f"{'category':<10}{'n':>4}{'correct':>9}{'rate':>8}")
    for category, row in result["per_category"].items():
        print(f"{category:<10}{row['n']:>4}{row['correct']:>9}{row['correct'] / row['n']:>8.0%}")
    print()
    print("failures:")
    for failure in result["failures"]:
        print(f"  {failure['id']}  label={failure['label']:<9}predicted={failure['predicted']:<9}rule={failure['rule']}")
    print()
    explained = result["failures"][:EXPLAINED_FAILURES]
    print(f"explained failures: {len(explained)}")
    for failure in explained:
        print(f"  {failure['id']}: {explain_failure(failure)}")
    ok = result["accuracy"] >= ACCEPTANCE and len(explained) >= EXPLAINED_FAILURES
    print()
    print("RESULT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
