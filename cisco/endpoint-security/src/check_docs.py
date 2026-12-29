#!/usr/bin/env python3
"""Check that the two documents the project asks for are actually complete.

    python3 src/check_docs.py

Fifteen controls across two fictional devices, and three open questions. The
checker counts them, so "done" is a count and not an opinion.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

REQUIRED_CONTROLS = 15
REQUIRED_QUESTIONS = 3
REQUIRED_DEVICES = {"laptop", "server"}


def parse_controls(path: Path) -> list[dict]:
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) != 5 or set(cells[0]) <= {"-", " "} or cells[0].lower() == "id":
            continue
        rows.append(dict(zip(("id", "device", "risk", "control", "check"), cells)))
    return rows


def parse_questions(path: Path) -> list[str]:
    return [line[2:].strip() for line in path.read_text(encoding="utf-8").splitlines() if line.startswith("- ")]


def check(controls: list[dict], questions: list[str]) -> list[str]:
    problems: list[str] = []
    if len(controls) != REQUIRED_CONTROLS:
        problems.append(f"expected {REQUIRED_CONTROLS} controls, found {len(controls)}")
    devices = {row["device"].lower() for row in controls}
    missing = REQUIRED_DEVICES - devices
    if missing:
        problems.append(f"no controls for: {', '.join(sorted(missing))}")
    for row in controls:
        for field in ("risk", "control", "check"):
            if len(row[field].split()) < 3:
                problems.append(f"{row['id']}: {field} is too short to be useful")
    if len(questions) != REQUIRED_QUESTIONS:
        problems.append(f"expected {REQUIRED_QUESTIONS} open questions, found {len(questions)}")
    for question in questions:
        if not question.endswith("?"):
            problems.append(f"not written as a question: {question[:40]}")
    return problems


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description="Check the controls and open questions.")
    parser.add_argument("--controls", type=Path, default=root / "docs" / "controls.md")
    parser.add_argument("--questions", type=Path, default=root / "docs" / "open-questions.md")
    args = parser.parse_args()

    controls = parse_controls(args.controls)
    questions = parse_questions(args.questions)
    problems = check(controls, questions)

    by_device: dict[str, int] = {}
    for row in controls:
        by_device[row["device"]] = by_device.get(row["device"], 0) + 1
    print("controls: " + ", ".join(f"{device} {count}" for device, count in sorted(by_device.items())))
    print(f"open questions: {len(questions)}")
    print()
    if problems:
        print("RESULT: FAIL")
        for problem in problems:
            print(f"  - {problem}")
        return 1
    print("RESULT: PASS - 15 controls across both devices, 3 open questions")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
