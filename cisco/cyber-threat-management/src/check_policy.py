#!/usr/bin/env python3
"""Check the policy page has the sections a policy needs, and the out-of-scope note.

    python3 src/check_policy.py
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

REQUIRED_SECTIONS = ("purpose", "scope", "rules", "roles", "review")


def check(text: str) -> list[str]:
    problems: list[str] = []
    headings = [
        re.sub(r"^[\d.\s]+", "", line.strip("# ")).lower()
        for line in text.splitlines()
        if line.startswith("## ")
    ]
    for section in REQUIRED_SECTIONS:
        if not any(heading.startswith(section) for heading in headings):
            problems.append(f"missing section: {section}")
    if "out of scope" not in text.lower():
        problems.append("the policy does not say what is out of scope")
    if "2.4" not in text:
        problems.append("the policy does not name the section 2.4 exclusion")
    obligations = text.lower().count(" must ") + text.lower().count(" needs ")
    if obligations < 3:
        problems.append("the rules are not written as obligations (fewer than three 'must' or 'needs')")
    return problems


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description="Check the policy page.")
    parser.add_argument("--policy", type=Path, default=root / "docs" / "policy.md")
    args = parser.parse_args()

    problems = check(args.policy.read_text(encoding="utf-8"))
    if problems:
        print("RESULT: FAIL")
        for problem in problems:
            print(f"  - {problem}")
        return 1
    print("RESULT: PASS - five sections, an explicit out-of-scope note naming section 2.4, and rules written as obligations")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
