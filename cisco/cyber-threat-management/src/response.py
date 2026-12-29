#!/usr/bin/env python3
"""Walk the five-stage response and check that each stage keeps evidence.

    python3 src/response.py

Five stages in order, one action each, and five pieces of evidence in total. The
project asks for the evidence to be preserved, so a stage without evidence fails
the check.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

STAGES = ("identify", "contain", "eradicate", "recover", "review")
REQUIRED_EVIDENCE = 5


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def check(response: dict) -> list[str]:
    problems: list[str] = []
    stages = response.get("stages") or []
    names = [stage.get("stage") for stage in stages]
    if names != list(STAGES):
        problems.append(f"expected the stages {', '.join(STAGES)} in order; found {', '.join(str(n) for n in names)}")
    for stage in stages:
        if len(stage.get("action", "").split()) < 5:
            problems.append(f"{stage.get('stage')}: the action is too short to be a step")
        if len(stage.get("evidence", "").split()) < 4:
            problems.append(f"{stage.get('stage')}: no evidence is preserved for this stage")
        if not stage.get("at"):
            problems.append(f"{stage.get('stage')}: no time is recorded")
    evidence = [stage.get("evidence") for stage in stages if stage.get("evidence")]
    if len(evidence) != REQUIRED_EVIDENCE:
        problems.append(f"expected {REQUIRED_EVIDENCE} pieces of evidence, found {len(evidence)}")
    return problems


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description="Walk the five-stage response.")
    parser.add_argument("--response", type=Path, default=root / "data" / "response.json")
    args = parser.parse_args()

    response = load(args.response)
    problems = check(response)
    print(response.get("exercise", ""))
    print()
    for index, stage in enumerate(response["stages"], start=1):
        print(f"{index}. {stage['stage']:<10}{stage['at']:<16}{stage['action']}")
        print(f"   evidence: {stage['evidence']}")
    print()
    if problems:
        print("RESULT: FAIL")
        for problem in problems:
            print(f"  - {problem}")
        return 1
    print(f"RESULT: PASS - five stages in order, {REQUIRED_EVIDENCE} pieces of evidence preserved")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
