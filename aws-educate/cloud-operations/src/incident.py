#!/usr/bin/env python3
"""Walk one incident through five stages and print how long each stage took.

    python3 src/incident.py data/incident.json

The timeline is a record of what a responder did and when, so the review at the
end can point at a stage instead of at a feeling.
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path

STAGES = ("detect", "acknowledge", "mitigate", "resolve", "review")


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def minutes_between(start: str, end: str) -> int:
    return int((datetime.fromisoformat(end) - datetime.fromisoformat(start)).total_seconds() // 60)


def walk(incident: dict) -> list[str]:
    events = incident["timeline"]
    missing = [stage for stage in STAGES if stage not in {event["stage"] for event in events}]
    if missing:
        raise ValueError(f"timeline is missing stages: {', '.join(missing)}")
    if [event["stage"] for event in events] != list(STAGES):
        raise ValueError("stages are out of order; the walk is detect -> acknowledge -> mitigate -> resolve -> review")

    lines = [f"incident: {incident['title']}", f"severity: {incident['severity']}", ""]
    for index, event in enumerate(events):
        took = ""
        if index:
            took = f"  (+{minutes_between(events[index - 1]['at'], event['at'])} min)"
        lines.append(f"{event['stage']:<12} {event['at'][11:16]}  {event['what']}{took}")
    total = minutes_between(events[0]["at"], events[-1]["at"])
    lines += ["", f"total time to review: {total} min"]
    return lines


def main() -> int:
    parser = argparse.ArgumentParser(description="Print an incident timeline.")
    parser.add_argument("path", type=Path, nargs="?", default=Path(__file__).resolve().parents[1] / "data" / "incident.json")
    args = parser.parse_args()
    try:
        lines = walk(load(args.path))
    except ValueError as error:
        print(f"cannot walk this timeline: {error}")
        return 1
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
