#!/usr/bin/env python3
"""Check a cloud design against the rules the project sets.

The project asks for eight services mapped to three layers, four roles and six
logged decisions. This script reads the design, checks it, and prints a report
with a layer diagram. Exit code 0 means the design is complete, 1 means a rule
is broken, 2 means the file itself could not be read.
"""

from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

REQUIRED_LAYERS = ("presentation", "application", "data")
REQUIRED_SERVICES = 8
REQUIRED_ROLES = 4
REQUIRED_DECISIONS = 6


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def check(design: dict) -> list[str]:
    """Return the list of rule violations; an empty list means the design passes."""
    problems: list[str] = []

    layers = design.get("layers") or {}
    missing_layers = [layer for layer in REQUIRED_LAYERS if layer not in layers]
    if missing_layers:
        problems.append(f"missing layers: {', '.join(missing_layers)}")
    extra_layers = [layer for layer in layers if layer not in REQUIRED_LAYERS]
    if extra_layers:
        problems.append(f"unexpected layers: {', '.join(extra_layers)}")

    services = design.get("services") or []
    names = [service.get("name", "") for service in services]
    if len(services) != REQUIRED_SERVICES:
        problems.append(f"expected {REQUIRED_SERVICES} services, found {len(services)}")
    if len(set(names)) != len(names):
        problems.append("two services share a name")
    for service in services:
        name = service.get("name", "?")
        if service.get("layer") not in REQUIRED_LAYERS:
            problems.append(f"{name}: layer {service.get('layer')!r} is not one of {', '.join(REQUIRED_LAYERS)}")
        if len(service.get("job", "").split()) < 4:
            problems.append(f"{name}: the job description is too thin to explain anything")

    used_layers = {service.get("layer") for service in services}
    for layer in REQUIRED_LAYERS:
        if layer not in used_layers:
            problems.append(f"layer {layer} has no service in it")

    roles = design.get("roles") or []
    if len(roles) != REQUIRED_ROLES:
        problems.append(f"expected {REQUIRED_ROLES} roles, found {len(roles)}")
    for role in roles:
        if not role.get("can"):
            problems.append(f"role {role.get('name', '?')}: nothing it can do")
        if not role.get("cannot"):
            problems.append(f"role {role.get('name', '?')}: nothing it cannot do, so the boundary is unstated")

    decisions = design.get("decisions") or []
    if len(decisions) != REQUIRED_DECISIONS:
        problems.append(f"expected {REQUIRED_DECISIONS} decisions, found {len(decisions)}")
    for decision in decisions:
        ident = decision.get("id", "?")
        for field in ("decision", "alternative", "reason"):
            if len(decision.get(field, "").split()) < 3:
                problems.append(f"{ident}: {field} is missing or too short to be a real entry")

    return problems


def layer_diagram(design: dict) -> str:
    """Draw the design as three stacked layers, each listing its services."""
    by_layer: dict[str, list[str]] = defaultdict(list)
    for service in design.get("services", []):
        by_layer[service.get("layer", "?")].append(service.get("name", "?"))

    width = 62
    lines = []
    for layer in REQUIRED_LAYERS:
        label = f"{layer.upper()} - {design.get('layers', {}).get(layer, '')}"
        lines.append("+" + "-" * width + "+")
        lines.append("| " + label[: width - 2].ljust(width - 2) + " |")
        lines.append("| " + ", ".join(sorted(by_layer[layer]))[: width - 2].ljust(width - 2) + " |")
    lines.append("+" + "-" * width + "+")
    return "\n".join(lines)


def report(design: dict, problems: list[str]) -> str:
    services = design.get("services", [])
    roles = design.get("roles", [])
    decisions = design.get("decisions", [])
    lines = [
        f"# Design check - {design.get('application', 'unnamed application')}",
        "",
        layer_diagram(design),
        "",
        f"services: {len(services)}/{REQUIRED_SERVICES}   roles: {len(roles)}/{REQUIRED_ROLES}   decisions: {len(decisions)}/{REQUIRED_DECISIONS}",
        "",
    ]
    if problems:
        lines.append("RESULT: FAIL")
        lines.extend(f"  - {problem}" for problem in problems)
    else:
        lines.append("RESULT: PASS - every rule holds")
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    path = Path(argv[1]) if len(argv) > 1 else Path(__file__).resolve().parents[1] / "design" / "design.json"
    try:
        design = load(path)
    except (OSError, json.JSONDecodeError) as error:
        print(f"cannot read {path}: {error}", file=sys.stderr)
        return 2
    problems = check(design)
    print(report(design, problems))
    return 0 if not problems else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
