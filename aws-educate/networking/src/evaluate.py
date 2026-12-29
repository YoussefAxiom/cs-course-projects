#!/usr/bin/env python3
"""Evaluate the paper test cases against the design's rules.

    python3 src/evaluate.py

A case is a source address and a port, and the answer is allow or deny, decided
from the inbound rules only. No packet is sent: this is the table a reviewer
signs off before anything is built.
"""

from __future__ import annotations

import argparse
import ipaddress
import json
from pathlib import Path


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def decide(design: dict, source: str, port: int) -> tuple[bool, str]:
    """Return (allowed, rule id that decided it), first matching rule wins.

    The rules are ordered on purpose, the way a firewall list is: a narrow allow
    (SSH from the public subnet) is written above the broad deny it has to beat,
    and anything that matches no rule is denied.
    """
    address = ipaddress.ip_address(source)
    for rule in design["rules"]:
        if rule["direction"] != "inbound":
            continue
        if rule["port"] not in (0, port):
            continue
        if address in ipaddress.ip_network(rule["source"], strict=True):
            return bool(rule["allow"]), rule["id"]
    return False, "-"


def evaluate(design: dict, cases: list[dict]) -> list[dict]:
    results = []
    for case in cases:
        allowed, rule = decide(design, case["source"], case["port"])
        results.append({**case, "actual": allowed, "rule": rule, "ok": allowed == case["expected"]})
    return results


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description="Evaluate the paper design tests.")
    parser.add_argument("--design", type=Path, default=root / "design" / "vpc.json")
    parser.add_argument("--cases", type=Path, default=root / "design" / "cases.json")
    args = parser.parse_args()

    results = evaluate(load(args.design), load(args.cases))
    print(f"{'case':<5}{'source':<17}{'port':<7}{'expected':<10}{'actual':<9}{'rule':<6}why")
    print("-" * 92)
    for result in results:
        print(
            f"{result['id']:<5}{result['source']:<17}{result['port']:<7}"
            f"{'allow' if result['expected'] else 'deny':<10}{'allow' if result['actual'] else 'deny':<9}"
            f"{result['rule']:<6}{result['why']}"
        )
    failures = [result for result in results if not result["ok"]]
    print()
    print(f"{len(results) - len(failures)}/{len(results)} cases match the design")
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
