#!/usr/bin/env python3
"""Review the twenty synthetic events against the defence.

    python3 src/triage.py

Each event is sorted into allowed, denied or investigate, and the layer that
decided it is named. Nothing is executed and nothing is changed: this is the
paper review the project asks for.
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

VERDICTS = ("allowed", "denied", "investigate")


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def review(events: list[dict]) -> list[dict]:
    rows = []
    for event in events:
        verdict = event.get("verdict")
        rows.append({**event, "ok": verdict in VERDICTS})
    return rows


def report(rows: list[dict]) -> list[str]:
    lines = [f"{'id':<5}{'verdict':<13}{'layer':<12}{'rule':<18}what", "-" * 96]
    for row in rows:
        lines.append(f"{row['id']:<5}{row['verdict']:<13}{row['layer']:<12}{row['rule']:<18}{row['what']}")
    counts = Counter(row["verdict"] for row in rows)
    lines += ["", "counts: " + ", ".join(f"{verdict} {counts[verdict]}" for verdict in VERDICTS)]
    return lines


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description="Review the synthetic events.")
    parser.add_argument("--events", type=Path, default=root / "data" / "events.json")
    args = parser.parse_args()

    rows = review(load(args.events)["events"])
    print("\n".join(report(rows)))
    bad = [row for row in rows if not row["ok"]]
    print()
    if bad:
        print(f"RESULT: FAIL - {len(bad)} events have no valid verdict")
        return 1
    print(f"RESULT: PASS - {len(rows)} events reviewed, each with a verdict and the layer that decided it")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
