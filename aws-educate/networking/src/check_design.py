#!/usr/bin/env python3
"""Check a VPC design on paper: subnets inside the VPC, no overlap, rules that make sense.

    python3 src/check_design.py            # check design/vpc.json and print the diagram
    python3 src/check_design.py --rules    # also print the rule table

Nothing here opens a socket. The whole project is arithmetic and tables, which is
the point: a design can be reviewed before anything is built.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from cidr import Block

VALID_PORTS = set(range(0, 65536))


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def check(design: dict) -> list[str]:
    problems: list[str] = []
    vpc = Block(design["vpc"]["cidr"])

    subnets = design.get("subnets") or []
    if len(subnets) != 2:
        problems.append(f"expected 2 subnets, found {len(subnets)}")

    blocks: list[tuple[str, Block]] = []
    for subnet in subnets:
        name = subnet.get("name", "?")
        try:
            block = Block(subnet["cidr"])
        except ValueError as error:
            problems.append(f"{name}: {error}")
            continue
        blocks.append((name, block))
        if not vpc.contains(block):
            problems.append(f"{name}: {block.cidr} is outside the VPC {vpc.cidr}")
        if block.usable_hosts < 2:
            problems.append(f"{name}: {block.cidr} has no usable hosts")
        if subnet.get("tier") not in ("public", "private"):
            problems.append(f"{name}: tier must be public or private")

    for index, (name_a, block_a) in enumerate(blocks):
        for name_b, block_b in blocks[index + 1 :]:
            if block_a.overlaps(block_b):
                problems.append(f"{name_a} and {name_b} overlap")

    if {subnet.get("tier") for subnet in subnets} != {"public", "private"}:
        problems.append("the design needs one public and one private subnet")

    rules = design.get("rules") or []
    if len(rules) != 8:
        problems.append(f"expected 8 rules, found {len(rules)}")
    for rule in rules:
        ident = rule.get("id", "?")
        port = rule.get("port")
        if not isinstance(port, int) or port not in VALID_PORTS:
            problems.append(f"{ident}: port {port!r} is not a port number")
        if rule.get("direction") not in ("inbound", "outbound"):
            problems.append(f"{ident}: direction must be inbound or outbound")
        try:
            Block(rule.get("source", ""))
        except ValueError:
            problems.append(f"{ident}: source {rule.get('source')!r} is not a CIDR block")
        if len(rule.get("why", "").split()) < 4:
            problems.append(f"{ident}: every rule needs a reason written out")

    dangerous = {"0.0.0.0/0"}
    for rule in rules:
        if rule.get("allow") and rule.get("port") in (22, 3389, 5432, 3306) and rule.get("source") in dangerous:
            problems.append(f"{rule.get('id')}: management or database port {rule.get('port')} open to the world")

    return problems


def diagram(design: dict) -> str:
    vpc = design["vpc"]
    lines = [f"VPC {vpc['cidr']}  ({vpc.get('name', '')}, {vpc.get('region', '')})"]
    for subnet in design.get("subnets", []):
        block = Block(subnet["cidr"])
        lines.append("  +" + "-" * 66 + "+")
        lines.append(f"  | {subnet['name']} [{subnet['tier']}] {block.cidr}".ljust(67) + "|")
        lines.append(f"  | {subnet.get('purpose', '')[:64]}".ljust(67) + "|")
        lines.append(f"  | usable {block.first_usable} - {block.last_usable} ({block.usable_hosts} hosts)".ljust(67) + "|")
    lines.append("  +" + "-" * 66 + "+")
    return "\n".join(lines)


def rule_table(design: dict) -> str:
    lines = [f"{'id':<4}{'dir':<10}{'port':<7}{'source':<20}{'allow':<7}why", "-" * 96]
    for rule in design.get("rules", []):
        lines.append(
            f"{rule['id']:<4}{rule['direction']:<10}{rule['port']:<7}{rule['source']:<20}"
            f"{'yes' if rule['allow'] else 'no':<7}{rule['why']}"
        )
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Check a VPC design and print it.")
    parser.add_argument("--design", type=Path, default=Path(__file__).resolve().parents[1] / "design" / "vpc.json")
    parser.add_argument("--rules", action="store_true", help="also print the rule table")
    args = parser.parse_args()

    design = load(args.design)
    problems = check(design)
    print(diagram(design))
    if args.rules:
        print()
        print(rule_table(design))
    print()
    if problems:
        print("RESULT: FAIL")
        for problem in problems:
            print(f"  - {problem}")
        return 1
    print("RESULT: PASS - subnets fit, nothing overlaps, every rule has a reason")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
