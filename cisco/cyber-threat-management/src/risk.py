#!/usr/bin/env python3
"""Score the risk register and check the response exercise.

    python3 src/risk.py            # the register, scored and ranked
    python3 src/response.py        # the five-stage response and its evidence

Scoring is likelihood x impact on a 1-5 scale, and every risk carries the control
that answers it and the person who owns it. A risk with no owner is a risk
nobody is doing anything about.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

REQUIRED_RISKS = 5
BANDS = ((20, "critical"), (12, "high"), (6, "medium"), (0, "low"))


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def band(score: int) -> str:
    for threshold, name in BANDS:
        if score >= threshold:
            return name
    return "low"


def scored(risks: list[dict]) -> list[dict]:
    rows = []
    for risk in risks:
        score = int(risk["likelihood"]) * int(risk["impact"])
        rows.append({**risk, "score": score, "band": band(score)})
    return sorted(rows, key=lambda row: (-row["score"], row["id"]))


def check(risks: list[dict]) -> list[str]:
    problems: list[str] = []
    if len(risks) != REQUIRED_RISKS:
        problems.append(f"expected {REQUIRED_RISKS} risks, found {len(risks)}")
    for risk in risks:
        for field in ("likelihood", "impact"):
            value = risk.get(field)
            if not isinstance(value, int) or not 1 <= value <= 5:
                problems.append(f"{risk.get('id')}: {field} must be 1-5, found {value!r}")
        if len(risk.get("control", "").split()) < 4:
            problems.append(f"{risk.get('id')}: the control is too short to say what is done")
        if risk.get("owner") not in ("owner", "operator", "reviewer"):
            problems.append(f"{risk.get('id')}: owner {risk.get('owner')!r} is not one of the three roles")
    return problems


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description="Score the risk register.")
    parser.add_argument("--risks", type=Path, default=root / "data" / "risks.json")
    args = parser.parse_args()

    risks = load(args.risks)["risks"]
    problems = check(risks)
    rows = scored(risks)

    print(f"{'id':<4}{'L':>2}{'I':>3}{'score':>7}  {'band':<9}{'owner':<10}risk")
    print("-" * 96)
    for row in rows:
        print(f"{row['id']:<4}{row['likelihood']:>2}{row['impact']:>3}{row['score']:>7}  {row['band']:<9}{row['owner']:<10}{row['risk']}")
    print()
    for row in rows:
        print(f"{row['id']}: control -> {row['control']}")
    print()
    if problems:
        print("RESULT: FAIL")
        for problem in problems:
            print(f"  - {problem}")
        return 1
    print("RESULT: PASS - five risks, each scored, owned and answered by a control")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
