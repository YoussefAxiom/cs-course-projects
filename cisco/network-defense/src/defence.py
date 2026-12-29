#!/usr/bin/env python3
"""Check a layered defence design and draw it.

    python3 src/defence.py

Ten rules with a reason each, five layers with controls, and five cases each
answered by a named control. Everything is on paper: no rule is applied to a
device, and nothing is scanned.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

REQUIRED_LAYERS = ("perimeter", "network", "host", "data", "people")
REQUIRED_RULES = 10
REQUIRED_CASES = 5


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def check(design: dict) -> list[str]:
    problems: list[str] = []
    layers = design.get("layers") or []
    names = [layer.get("name") for layer in layers]
    if set(names) != set(REQUIRED_LAYERS):
        problems.append(f"expected the layers {', '.join(REQUIRED_LAYERS)}; found {', '.join(str(n) for n in names)}")
    for layer in layers:
        controls = layer.get("controls") or []
        if len(controls) < 2:
            problems.append(f"layer {layer.get('name')}: fewer than two controls")
        if len(layer.get("job", "").split()) < 4:
            problems.append(f"layer {layer.get('name')}: the job is too short to say what the layer decides")

    rules = design.get("rules") or []
    if len(rules) != REQUIRED_RULES:
        problems.append(f"expected {REQUIRED_RULES} rules, found {len(rules)}")
    for rule in rules:
        if len(rule.get("why", "").split()) < 5:
            problems.append(f"{rule.get('id')}: the reason is too short to justify the rule")

    dangerous = [rule for rule in rules
                 if rule.get("allow") and rule.get("port") in (22, 3389, 445, 5432)
                 and rule.get("from") in ("internet", "guest-wifi")]
    for rule in dangerous:
        problems.append(f"{rule['id']}: management or file-sharing port open from {rule['from']}")

    cases = design.get("cases") or []
    if len(cases) != REQUIRED_CASES:
        problems.append(f"expected {REQUIRED_CASES} cases, found {len(cases)}")
    known_controls = {control for layer in layers for control in layer.get("controls", [])}
    for case in cases:
        if case.get("layer") not in REQUIRED_LAYERS:
            problems.append(f"{case.get('id')}: layer {case.get('layer')!r} is not one of the five")
        if case.get("control") not in known_controls:
            problems.append(f"{case.get('id')}: control {case.get('control')!r} is not listed in any layer")

    return problems


def diagram(design: dict) -> str:
    width = 74
    lines = [design.get("network", ""), ""]
    for layer in design["layers"]:
        lines.append("+" + "-" * width + "+")
        lines.append(f"| {layer['name'].upper():<{width - 2}} |")
        lines.append(f"|   {layer['job'][:width - 6]:<{width - 6}} |")
        for control in layer["controls"]:
            lines.append(f"|   - {control[:width - 8]:<{width - 8}} |")
    lines.append("+" + "-" * width + "+")
    return "\n".join(lines)


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description="Check and draw the layered defence.")
    parser.add_argument("--design", type=Path, default=root / "design" / "defence.json")
    args = parser.parse_args()

    design = load(args.design)
    problems = check(design)
    print(diagram(design))
    print()
    print(f"rules: {len(design['rules'])}   cases: {len(design['cases'])}")
    if problems:
        print("RESULT: FAIL")
        for problem in problems:
            print(f"  - {problem}")
        return 1
    print("RESULT: PASS - five layers, ten justified rules, five cases each answered by a named control")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
