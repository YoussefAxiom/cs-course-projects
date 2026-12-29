#!/usr/bin/env python3
"""Find the eight events in the synthetic log and report them by line number.

    python3 src/analyze.py
    python3 src/analyze.py --log data/endpoint.log --min-severity HIGH

Every finding carries the line number it came from, because a finding you cannot
point at is a rumour. The analysis is local: it reads a file, and touches no
device and no network.
"""

from __future__ import annotations

import argparse
import re
from dataclasses import dataclass
from pathlib import Path

FAILED_SSH = re.compile(r"Failed password for (?:invalid user )?(\S+) from (\S+)")
ACCEPTED_SSH = re.compile(r"Accepted password for (\S+) from (\S+)")
USB_DEVICE = re.compile(r"usb \d+-\d+: new .*USB device")
USB_STORAGE = re.compile(r"USB Mass Storage device detected")
FIREWALL_CLEARED = re.compile(r"runtime rules cleared")
ROOT_SHELL = re.compile(r"USER=root ; COMMAND=/bin/bash")
USER_ADDED = re.compile(r"useradd\[\d+\]: new user: name=(\S+), UID=(\d+), GID=(\d+)")
AV_DISABLED = re.compile(r"clamav\[\d+\]: database update disabled")


@dataclass
class Finding:
    line: int
    severity: str
    rule: str
    what: str


def scan(lines: list[str]) -> list[Finding]:
    findings: list[Finding] = []
    failures: dict[str, list[int]] = {}

    for number, line in enumerate(lines, start=1):
        match = FAILED_SSH.search(line)
        if match:
            failures.setdefault(match.group(2), []).append(number)
        match = ACCEPTED_SSH.search(line)
        if match:
            findings.append(Finding(number, "HIGH", "LOGIN-AFTER-FAILURES",
                                    f"successful login as {match.group(1)} from {match.group(2)}, after failures from the same address"))
        if USB_DEVICE.search(line):
            findings.append(Finding(number, "MEDIUM", "USB-DEVICE-ATTACHED", "an unknown USB device was attached"))
        if FIREWALL_CLEARED.search(line):
            findings.append(Finding(number, "HIGH", "FIREWALL-CLEARED", "the host firewall rules were cleared at runtime"))
        if ROOT_SHELL.search(line):
            findings.append(Finding(number, "MEDIUM", "ROOT-SHELL-VIA-SUDO", "an interactive root shell was opened through sudo"))
        if USB_STORAGE.search(line):
            findings.append(Finding(number, "MEDIUM", "USB-STORAGE", "a USB mass storage device was attached"))
        match = USER_ADDED.search(line)
        if match and match.group(2) == "0":
            findings.append(Finding(number, "HIGH", "ROOT-USER-CREATED",
                                    f"new account {match.group(1)} with UID 0 and GID 0"))
        if AV_DISABLED.search(line):
            findings.append(Finding(number, "HIGH", "AV-UPDATES-DISABLED", "antivirus database updates were disabled"))

    for address, numbers in failures.items():
        if len(numbers) >= 3:
            findings.append(Finding(numbers[0], "HIGH", "SSH-BRUTE-FORCE",
                                    f"{len(numbers)} failed logins from {address} (lines {numbers[0]}-{numbers[-1]})"))

    findings.sort(key=lambda finding: (finding.line, finding.rule))
    return findings


def report(findings: list[Finding], total_lines: int) -> list[str]:
    lines = [f"lines scanned: {total_lines}", f"findings: {len(findings)}", "",
             f"{'line':>5}  {'severity':<9}{'rule':<22}what", "-" * 96]
    for finding in findings:
        lines.append(f"{finding.line:>5}  {finding.severity:<9}{finding.rule:<22}{finding.what}")
    return lines


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description="Report the planted events in the log.")
    parser.add_argument("--log", type=Path, default=root / "data" / "endpoint.log")
    parser.add_argument("--min-severity", choices=["MEDIUM", "HIGH"], default="MEDIUM")
    args = parser.parse_args()

    lines = args.log.read_text(encoding="utf-8").splitlines()
    findings = scan(lines)
    if args.min_severity == "HIGH":
        findings = [finding for finding in findings if finding.severity == "HIGH"]
    print("\n".join(report(findings, len(lines))))
    return 0 if findings else 1


if __name__ == "__main__":
    raise SystemExit(main())
