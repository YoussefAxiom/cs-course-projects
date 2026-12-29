#!/usr/bin/env python3
"""Score a prompt against a human's marks, honestly.

    python3 src/evaluate.py

`evaluations.json` starts empty on purpose: nobody has run these prompts, so
there is nothing to score. Fill it in only when a person has actually judged an
answer, and this script will report the pass rate instead of inventing one.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def score(notebook: dict, evaluations: list[dict]) -> dict:
    prompts = {prompt["id"]: prompt for prompt in notebook["prompts"]}
    rows = []
    for evaluation in evaluations:
        ident = evaluation.get("id")
        if ident not in prompts:
            rows.append({"id": ident, "status": "unknown prompt"})
            continue
        criteria = prompts[ident]["criteria"]
        marks = evaluation.get("marks") or {}
        missing = [criterion for criterion in criteria if criterion not in marks]
        passed = sum(1 for criterion in criteria if marks.get(criterion) is True)
        rows.append({
            "id": ident,
            "status": "complete" if not missing else f"missing {len(missing)} marks",
            "passed": passed,
            "of": len(criteria),
            "ok": not missing and passed == len(criteria),
        })
    complete = [row for row in rows if row.get("status") == "complete"]
    return {
        "rows": rows,
        "evaluated": len(complete),
        "of": len(prompts),
        "passed": sum(1 for row in complete if row["ok"]),
    }


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description="Score evaluated prompts.")
    parser.add_argument("--prompts", type=Path, default=root / "prompts" / "prompts.json")
    parser.add_argument("--evaluations", type=Path, default=root / "prompts" / "evaluations.json")
    args = parser.parse_args()

    notebook = load(args.prompts)
    evaluations = load(args.evaluations).get("evaluations", [])
    result = score(notebook, evaluations)

    for row in result["rows"]:
        print(f"  {row['id']}: {row['status']}")
    print()
    if result["evaluated"] == 0:
        print(f"0 of {result['of']} prompts have been evaluated. Nothing is claimed about model output, by design.")
        return 0
    print(f"{result['passed']}/{result['evaluated']} evaluated prompts passed every criterion "
          f"({result['of'] - result['evaluated']} not evaluated yet)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
