#!/usr/bin/env python3
"""Answer the eight expected-connection cases from the paper rules.

    python3 src/connections.py

No scanning, no ping, no packets. A case names a device, a destination and a
port; the answer comes from the rules in design/network.json, first match wins,
exactly like a firewall list.
"""

from __future__ import annotations

import argparse
import ipaddress
import json
from pathlib import Path


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def subnet_of(design: dict, device_name: str) -> str | None:
    for device in design["devices"]:
        if device["name"] == device_name:
            return device["subnet"]
    return None


def decide(design: dict, case: dict) -> tuple[bool, str]:
    source_subnet = subnet_of(design, case["from"])
    if source_subnet is None:
        return False, "unknown-source"

    target = case["to"]
    if target in {"wan", "internet"}:
        destination = "wan"
    elif target in {subnet["name"] for subnet in design["subnets"]}:
        destination = target
    else:
        destination = subnet_of(design, target) or "wan"

    # Same subnet: the switch forwards it, nothing else is consulted.
    if destination == source_subnet:
        return True, "same-subnet"

    for rule in design["rules"]:
        if rule["from"] != source_subnet or rule["to"] != destination:
            continue
        if rule["port"] not in (0, case["port"]):
            continue
        return bool(rule["allow"]), rule["id"]
    return False, "default-deny"


def evaluate(design: dict) -> list[dict]:
    results = []
    for case in design["cases"]:
        allowed, rule = decide(design, case)
        results.append({**case, "actual": allowed, "rule": rule, "ok": allowed == case["expected"]})
    return results


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description="Answer the expected-connection cases.")
    parser.add_argument("--design", type=Path, default=root / "design" / "network.json")
    args = parser.parse_args()

    results = evaluate(load(args.design))
    print(f"{'case':<5}{'from':<15}{'to':<16}{'port':<6}{'expected':<10}{'actual':<9}{'rule':<14}why")
    print("-" * 100)
    for result in results:
        print(f"{result['id']:<5}{result['from']:<15}{result['to']:<16}{result['port']:<6}"
              f"{'allow' if result['expected'] else 'deny':<10}{'allow' if result['actual'] else 'deny':<9}"
              f"{result['rule']:<14}{result['why']}")
    failures = [result for result in results if not result["ok"]]
    print()
    print(f"{len(results) - len(failures)}/{len(results)} cases match the design")
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
