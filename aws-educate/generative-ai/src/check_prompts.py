#!/usr/bin/env python3
"""Check the prompt notebook and render it as a document.

    python3 src/check_prompts.py              # check, print a coverage table
    python3 src/check_prompts.py --render     # also write docs/notebook.md

The project is paper work: six prompts, what each one is for, how its answer
would be judged, and what could go wrong. Nothing here calls a model, and the
checker refuses any prompt whose file claims a real output.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

MIN_CRITERIA = 2
MIN_RISKS = 1
BANNED_CLAIMS = ("as an ai", "the model said", "output:", "gpt said", "gemini said")


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def check(notebook: dict) -> list[str]:
    problems: list[str] = []
    prompts = notebook.get("prompts") or []
    if len(prompts) != 6:
        problems.append(f"expected 6 prompts, found {len(prompts)}")

    ids = [prompt.get("id", "") for prompt in prompts]
    if len(set(ids)) != len(ids):
        problems.append("two prompts share an id")

    for prompt in prompts:
        ident = prompt.get("id", "?")
        if len(prompt.get("purpose", "").split()) < 4:
            problems.append(f"{ident}: the purpose is too short to say what it is for")
        if len(prompt.get("prompt", "").split()) < 8:
            problems.append(f"{ident}: the prompt itself is too short to be usable")
        criteria = prompt.get("criteria") or []
        if len(criteria) < MIN_CRITERIA:
            problems.append(f"{ident}: needs at least {MIN_CRITERIA} evaluation criteria")
        risks = prompt.get("risks") or []
        if len(risks) < MIN_RISKS:
            problems.append(f"{ident}: needs at least {MIN_RISKS} named risk")
        if len(prompt.get("bad_output", "").split()) < 3:
            problems.append(f"{ident}: no description of what a bad answer looks like")

    blob = json.dumps(notebook, ensure_ascii=False).lower()
    for phrase in BANNED_CLAIMS:
        if phrase in blob:
            problems.append(f"the notebook claims a real model output ({phrase!r}); this project is paper only")

    return problems


def coverage(notebook: dict) -> str:
    lines = [f"{'id':<5}{'purpose':<58}{'criteria':>9}{'risks':>7}", "-" * 79]
    for prompt in notebook.get("prompts", []):
        purpose = prompt.get("purpose", "")[:55]
        lines.append(f"{prompt['id']:<5}{purpose:<58}{len(prompt.get('criteria', [])):>9}{len(prompt.get('risks', [])):>7}")
    return "\n".join(lines)


def render(notebook: dict) -> str:
    lines = ["# Prompt notebook", "", notebook.get("scope", ""), "",
             "| id | purpose | criteria | risks |", "| --- | --- | --- | --- |"]
    for prompt in notebook["prompts"]:
        lines.append(f"| {prompt['id']} | {prompt['purpose']} | {len(prompt['criteria'])} | {len(prompt['risks'])} |")
    for prompt in notebook["prompts"]:
        lines += ["", f"## {prompt['id']} - {prompt['purpose']}", "", "**Prompt**", "", "```text",
                  prompt["prompt"], "```", "", "**How an answer would be judged**", ""]
        lines += [f"- {criterion}" for criterion in prompt["criteria"]]
        lines += ["", "**What could go wrong**", ""]
        lines += [f"- {risk}" for risk in prompt["risks"]]
        lines += ["", f"**What a bad answer looks like:** {prompt['bad_output']}"]
    return "\n".join(lines) + "\n"


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description="Check and render the prompt notebook.")
    parser.add_argument("--prompts", type=Path, default=root / "prompts" / "prompts.json")
    parser.add_argument("--render", action="store_true", help="write docs/notebook.md")
    args = parser.parse_args()

    notebook = load(args.prompts)
    problems = check(notebook)
    print(coverage(notebook))
    print()
    if problems:
        print("RESULT: FAIL")
        for problem in problems:
            print(f"  - {problem}")
        return 1
    print("RESULT: PASS - 6 prompts, every one with criteria, risks and a description of a bad answer")
    if args.render:
        out = root / "docs" / "notebook.md"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(render(notebook), encoding="utf-8")
        print(f"rendered {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
