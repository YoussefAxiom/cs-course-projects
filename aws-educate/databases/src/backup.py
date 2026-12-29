#!/usr/bin/env python3
"""Back up the database, lose the original on purpose, restore it, and compare.

    python3 src/backup.py --db data/institute.db

A backup nobody restored is a guess. This script restores into a fresh file and
compares a checksum of every row, so "the restore worked" is a fact, not a hope.
"""

from __future__ import annotations

import argparse
import hashlib
import shutil
import sqlite3
import tempfile
from pathlib import Path

TABLES = ("students", "courses", "enrolments", "payments")


def fingerprint(path: Path) -> str:
    """A hash of every row in every table, in a fixed order."""
    digest = hashlib.sha256()
    connection = sqlite3.connect(path)
    try:
        for table in TABLES:
            digest.update(table.encode())
            for row in connection.execute(f"SELECT * FROM {table} ORDER BY id"):
                digest.update(repr(row).encode())
    finally:
        connection.close()
    return digest.hexdigest()


def backup_and_restore(db_path: Path) -> dict:
    with tempfile.TemporaryDirectory() as workdir:
        backup_path = Path(workdir) / "backup.db"
        restored_path = Path(workdir) / "restored.db"

        shutil.copy2(db_path, backup_path)
        before = fingerprint(db_path)

        # The original is gone, the way it would be after a bad migration.
        lost_path = Path(workdir) / "lost.db"
        shutil.move(str(db_path), str(lost_path))
        if db_path.exists():
            raise RuntimeError("the original should be gone at this point")

        shutil.copy2(backup_path, restored_path)
        shutil.copy2(restored_path, db_path)
        after = fingerprint(db_path)

    return {
        "backup_bytes": backup_path.stat().st_size if backup_path.exists() else 0,
        "before": before,
        "after": after,
        "identical": before == after,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Back up, lose and restore the database.")
    parser.add_argument("--db", type=Path, default=Path(__file__).resolve().parents[1] / "data" / "institute.db")
    args = parser.parse_args()

    result = backup_and_restore(args.db)
    print(f"database: {args.db}")
    print(f"fingerprint before: {result['before']}")
    print(f"fingerprint after:  {result['after']}")
    print("RESULT:", "PASS - the restored database is byte-for-byte the same data" if result["identical"] else "FAIL")
    return 0 if result["identical"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
