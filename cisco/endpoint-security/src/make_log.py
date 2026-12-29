#!/usr/bin/env python3
"""Write a 300-line synthetic endpoint log with exactly eight planted events.

    python3 src/make_log.py --out data/endpoint.log --seed 3

The log is invented. Every line looks like an ordinary system line, and eight of
them are the events the analysis is supposed to find. The line numbers are fixed
by the seed, so the report can be checked against the file.
"""

from __future__ import annotations

import argparse
import random
from datetime import datetime, timedelta
from pathlib import Path

TOTAL_LINES = 300

PLANTED: list[tuple[int, str]] = [
    (37, "sshd[{pid}]: Failed password for invalid user admin from 203.0.113.44 port 51422 ssh2"),
    (38, "sshd[{pid}]: Failed password for invalid user admin from 203.0.113.44 port 51430 ssh2"),
    (39, "sshd[{pid}]: Failed password for invalid user root from 203.0.113.44 port 51438 ssh2"),
    (40, "sshd[{pid}]: Accepted password for deploy from 203.0.113.44 port 51444 ssh2"),
    (118, "kernel: usb 1-3: new high-speed USB device number 7 using xhci_hcd"),
    (121, "kernel: usb-storage 1-3:1.0: USB Mass Storage device detected"),
    (204, "useradd[3187]: new user: name=svc_backup, UID=0, GID=0, home=/root, shell=/bin/bash"),
    (256, "clamav[901]: database update disabled by policy flag --no-freshclam"),
    (262, "firewalld[802]: runtime rules cleared by request of uid 0"),
    (289, "sudo:   deploy : TTY=pts/1 ; PWD=/var/www ; USER=root ; COMMAND=/bin/bash"),
]

BENIGN = [
    "systemd[1]: Started Daily apt download activities.",
    "systemd[1]: Starting Daily apt upgrade and clean activities...",
    "cron[{pid}]: (root) CMD (/usr/local/bin/healthcheck.sh)",
    "sshd[{pid}]: Connection closed by 198.51.100.7 port 40222 [preauth]",
    "kernel: [UFW BLOCK] IN=eth0 OUT= SRC=198.51.100.9 DST=10.0.2.7 PROTO=TCP DPT=23",
    "NetworkManager[712]: <info> device (eth0): state change: activated -> activated",
    "systemd-resolved[640]: Using system hostname 'studio-server'.",
    "sudo:   youssef : TTY=pts/0 ; PWD=/home/youssef ; USER=root ; COMMAND=/usr/bin/apt update",
    "kernel: EXT4-fs (sda1): mounted filesystem with ordered data mode.",
    "systemd[1]: Started Session 41 of user youssef.",
]


def generate(seed: int = 3, total: int = TOTAL_LINES) -> list[str]:
    rng = random.Random(seed)
    start = datetime(2026, 12, 28, 6, 0, 0)
    planted = dict(PLANTED)
    lines = []
    for number in range(1, total + 1):
        stamp = (start + timedelta(minutes=number * 2)).strftime("%Y-%m-%dT%H:%M:%S")
        if number in planted:
            body = planted[number].format(pid=rng.randint(1000, 9999))
        else:
            body = rng.choice(BENIGN).format(pid=rng.randint(1000, 9999))
        lines.append(f"{stamp} {body}")
    return lines


def write(lines: list[str], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description="Write a synthetic endpoint log.")
    parser.add_argument("--out", type=Path, default=root / "data" / "endpoint.log")
    parser.add_argument("--seed", type=int, default=3)
    args = parser.parse_args()
    lines = generate(args.seed)
    write(lines, args.out)
    print(f"wrote {len(lines)} lines to {args.out} ({len(PLANTED)} planted events)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
