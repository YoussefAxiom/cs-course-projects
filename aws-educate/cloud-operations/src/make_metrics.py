#!/usr/bin/env python3
"""Generate a synthetic metrics CSV: one row a minute for a fictional API.

    python3 src/make_metrics.py --minutes 30 --seed 7 --out data/metrics.csv

Nothing here comes from a real system. The numbers are made up on purpose, with
two planted incidents so the alert rules have something to find, and the same
seed always produces the same file.
"""

from __future__ import annotations

import argparse
import csv
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

FIELDS = ["minute", "requests", "cpu_pct", "mem_pct", "disk_pct", "latency_p95_ms", "error_rate_pct"]


def generate(minutes: int = 30, seed: int = 7) -> list[dict]:
    rng = random.Random(seed)
    start = datetime(2026, 12, 29, 9, 0, tzinfo=timezone.utc)
    rows = []
    for minute in range(minutes):
        # A quiet API with a slow disk creep and two bad windows.
        requests = rng.randint(40, 70)
        cpu = rng.uniform(18, 35)
        mem = rng.uniform(40, 55)
        disk = 62 + minute * 0.7          # creeps past 80% late in the run
        latency = rng.uniform(90, 160)
        errors = rng.uniform(0.0, 0.6)

        if 8 <= minute < 12:               # planted incident: CPU saturation
            cpu = rng.uniform(88, 96)
            latency = rng.uniform(300, 420)
        if 18 <= minute < 21:              # planted incident: memory + errors
            mem = rng.uniform(92, 97)
            errors = rng.uniform(6, 11)
            latency = rng.uniform(820, 1200)

        rows.append(
            {
                "minute": (start + timedelta(minutes=minute)).isoformat(),
                "requests": requests,
                "cpu_pct": round(cpu, 1),
                "mem_pct": round(mem, 1),
                "disk_pct": round(min(disk, 99), 1),
                "latency_p95_ms": round(latency, 1),
                "error_rate_pct": round(errors, 2),
            }
        )
    return rows


def write(rows: list[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    parser = argparse.ArgumentParser(description="Write a synthetic metrics CSV.")
    parser.add_argument("--minutes", type=int, default=30)
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parents[1] / "data" / "metrics.csv")
    args = parser.parse_args()
    rows = generate(args.minutes, args.seed)
    write(rows, args.out)
    print(f"wrote {len(rows)} rows to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
