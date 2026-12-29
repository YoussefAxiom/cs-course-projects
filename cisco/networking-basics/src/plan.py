#!/usr/bin/env python3
"""Check the address plan and draw the topology.

    python3 src/plan.py            # validate, print the address table
    python3 src/plan.py --topology # also print the ASCII topology

The checks are the ones that matter on paper: every address inside its subnet, no
address used twice, nothing on the network or broadcast address, a gateway in
each subnet, and exactly twelve addresses in the table.
"""

from __future__ import annotations

import argparse
import ipaddress
import json
from collections import Counter
from pathlib import Path

EXPECTED_ADDRESSES = 12


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def check(design: dict) -> list[str]:
    problems: list[str] = []
    subnets = {subnet["name"]: ipaddress.ip_network(subnet["cidr"], strict=True) for subnet in design["subnets"]}

    for name, network in subnets.items():
        gateway = design["subnets"][[s["name"] for s in design["subnets"]].index(name)]["gateway"]
        if ipaddress.ip_address(gateway) not in network:
            problems.append(f"{name}: gateway {gateway} is not inside {network}")

    devices = design.get("devices") or []
    if len(devices) != EXPECTED_ADDRESSES:
        problems.append(f"expected {EXPECTED_ADDRESSES} addresses in the table, found {len(devices)}")

    addresses = [device["ip"] for device in devices]
    for address, count in Counter(addresses).items():
        if count > 1:
            problems.append(f"{address} is used by {count} devices")

    for device in devices:
        network = subnets.get(device["subnet"])
        if network is None:
            problems.append(f"{device['name']}: unknown subnet {device['subnet']}")
            continue
        address = ipaddress.ip_address(device["ip"])
        if address not in network:
            problems.append(f"{device['name']}: {device['ip']} is outside {network}")
        if address == network.network_address:
            problems.append(f"{device['name']}: {device['ip']} is the network address")
        if address == network.broadcast_address:
            problems.append(f"{device['name']}: {device['ip']} is the broadcast address")
        if len(device.get("role", "").split()) < 2:
            problems.append(f"{device['name']}: the role is too short to say what it does")

    for subnet in design["subnets"]:
        network = subnets[subnet["name"]]
        gateways = [d for d in devices if d["subnet"] == subnet["name"] and d["ip"] == subnet["gateway"]]
        if not gateways:
            problems.append(f"{subnet['name']}: no device holds the gateway address {subnet['gateway']}")
        if network.num_addresses - 2 < len([d for d in devices if d["subnet"] == subnet["name"]]):
            problems.append(f"{subnet['name']}: more devices than usable addresses")

    first, second = design["subnets"][0], design["subnets"][1]
    if subnets[first["name"]].overlaps(subnets[second["name"]]):
        problems.append("the two subnets overlap")

    return problems


def address_table(design: dict) -> str:
    lines = [f"{'device':<16}{'subnet':<12}{'address':<17}{'role'}", "-" * 80]
    for device in design["devices"]:
        lines.append(f"{device['name']:<16}{device['subnet']:<12}{device['ip']:<17}{device['role']}")
    return "\n".join(lines)


def topology(design: dict) -> str:
    lines = ["internet", "   |", " router (192.168.10.1)"]
    for subnet in design["subnets"]:
        lines.append(f"   +-- VLAN {subnet['vlan']}  {subnet['name']}  {subnet['cidr']}")
        members = [device for device in design["devices"] if device["subnet"] == subnet["name"]]
        for index, device in enumerate(members):
            branch = "       +--" if index < len(members) - 1 else "       \\--"
            lines.append(f"{branch} {device['name']} ({device['ip']})")
    return "\n".join(lines)


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description="Check a home and office address plan.")
    parser.add_argument("--design", type=Path, default=root / "design" / "network.json")
    parser.add_argument("--topology", action="store_true")
    args = parser.parse_args()

    design = load(args.design)
    problems = check(design)
    print(address_table(design))
    if args.topology:
        print()
        print(topology(design))
    print()
    if problems:
        print("RESULT: FAIL")
        for problem in problems:
            print(f"  - {problem}")
        return 1
    print("RESULT: PASS - 12 addresses, no duplicates, no network or broadcast addresses, a gateway in each subnet")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
