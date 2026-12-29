#!/usr/bin/env python3
"""Run one compute configuration through a scripted day and print the run log.

    python3 src/simulate.py configs/small.json scenario.json
    python3 src/simulate.py configs/large.json scenario.json --out run-log.txt

The log is deterministic: the same config and the same scenario always produce
the same numbers, so a run can be compared with the one in the README.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from instance import Instance, InvalidTransition


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def simulate(config: dict, scenario: list[dict]) -> tuple[Instance, list[str]]:
    instance = Instance(
        name=config["name"],
        vcpu=config["vcpu"],
        memory_gb=config["memory_gb"],
        disk_gb=config["disk_gb"],
        price_per_hour=config["price_per_hour"],
    )
    log = [f"config: {instance.describe()}", f"workload: {config.get('workload', '-')}", ""]
    for step, event in enumerate(scenario, start=1):
        try:
            state = instance.apply(event["action"], int(event.get("seconds", 0)))
        except InvalidTransition as error:
            log.append(f"step {step}: REFUSED - {error}")
            continue
        log.append(f"step {step}: {event['action']:<9} -> {state:<10} running_total={instance.running_seconds}s cost={instance.cost}")
    log += ["", f"final state: {instance.state}", f"running time: {instance.running_seconds}s ({instance.running_seconds / 3600:.2f} h)",
            f"cost: {instance.cost}", f"if it had run all day: {round(24 * instance.price_per_hour, 4)}"]
    return instance, log


def main() -> int:
    parser = argparse.ArgumentParser(description="Simulate a compute instance for a day.")
    parser.add_argument("config", type=Path)
    parser.add_argument("scenario", type=Path, nargs="?", default=Path(__file__).resolve().parents[1] / "scenario.json")
    parser.add_argument("--out", type=Path, help="also write the log to this file")
    args = parser.parse_args()

    _, log = simulate(load_json(args.config), load_json(args.scenario))
    text = "\n".join(log)
    print(text)
    if args.out:
        args.out.write_text(text + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
