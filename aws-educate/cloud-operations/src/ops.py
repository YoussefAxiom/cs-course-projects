#!/usr/bin/env python3
"""Read the metrics CSV, print a small dashboard, and raise the alerts.

    python3 src/ops.py data/metrics.csv

Five rules, each with a threshold and, where it matters, a duration. The exit
code is 1 when at least one CRITICAL alert fired, 0 otherwise, so the script can
sit in a pipeline and fail a run the same way a monitoring check would.
"""

from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
from pathlib import Path
from statistics import mean

CONSECUTIVE_SAMPLES = 3


@dataclass
class Alert:
    rule: str
    severity: str
    minute: str
    detail: str


def read_rows(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    if not rows:
        raise SystemExit(f"{path} has no rows")
    return rows


def evaluate(rows: list[dict]) -> list[Alert]:
    alerts: list[Alert] = []
    for index, row in enumerate(rows):
        minute = row["minute"]
        if float(row["disk_pct"]) > 80:
            alerts.append(Alert("DISK_PRESSURE", "WARNING", minute, f"disk {row['disk_pct']}% > 80%"))
        if float(row["mem_pct"]) > 90:
            alerts.append(Alert("MEMORY_PRESSURE", "CRITICAL", minute, f"memory {row['mem_pct']}% > 90%"))
        if float(row["latency_p95_ms"]) > 800:
            alerts.append(Alert("LATENCY_SLO", "CRITICAL", minute, f"p95 {row['latency_p95_ms']} ms > 800 ms"))
        if float(row["error_rate_pct"]) > 5:
            alerts.append(Alert("ERROR_BUDGET", "CRITICAL", minute, f"errors {row['error_rate_pct']}% > 5%"))
        window = rows[max(0, index - CONSECUTIVE_SAMPLES + 1) : index + 1]
        if len(window) == CONSECUTIVE_SAMPLES and all(float(r["cpu_pct"]) > 85 for r in window):
            alerts.append(
                Alert("CPU_SATURATION", "CRITICAL", minute, f"cpu above 85% for {CONSECUTIVE_SAMPLES} samples")
            )
    return alerts


def dashboard(rows: list[dict]) -> str:
    metrics = ["requests", "cpu_pct", "mem_pct", "disk_pct", "latency_p95_ms", "error_rate_pct"]
    lines = [f"{'metric':<16}{'last':>10}{'min':>10}{'max':>10}{'mean':>10}", "-" * 56]
    for metric in metrics:
        values = [float(row[metric]) for row in rows]
        lines.append(f"{metric:<16}{values[-1]:>10.1f}{min(values):>10.1f}{max(values):>10.1f}{mean(values):>10.1f}")
    return "\n".join(lines)


def summarise(alerts: list[Alert]) -> str:
    if not alerts:
        return "no alerts fired"
    by_rule: dict[str, int] = {}
    for alert in alerts:
        by_rule[alert.rule] = by_rule.get(alert.rule, 0) + 1
    parts = [f"{rule} x{count}" for rule, count in sorted(by_rule.items())]
    critical = sum(1 for alert in alerts if alert.severity == "CRITICAL")
    return f"{len(alerts)} alerts ({critical} critical): " + ", ".join(parts)


def main() -> int:
    parser = argparse.ArgumentParser(description="Dashboard and alerts over a metrics CSV.")
    parser.add_argument("csv_path", type=Path, nargs="?", default=Path(__file__).resolve().parents[1] / "data" / "metrics.csv")
    args = parser.parse_args()

    rows = read_rows(args.csv_path)
    alerts = evaluate(rows)

    print(f"metrics: {args.csv_path.name}, {len(rows)} samples, {rows[0]['minute']} -> {rows[-1]['minute']}")
    print()
    print(dashboard(rows))
    print()
    print("alerts (first 12):")
    for alert in alerts[:12]:
        print(f"  {alert.severity:<8} {alert.minute[11:16]}  {alert.rule:<16} {alert.detail}")
    if len(alerts) > 12:
        print(f"  ... {len(alerts) - 12} more")
    print()
    print(summarise(alerts))
    return 1 if any(alert.severity == "CRITICAL" for alert in alerts) else 0


if __name__ == "__main__":
    raise SystemExit(main())
