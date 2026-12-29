#!/usr/bin/env python3
"""The twelve queries the project asks for, each with a name and a result.

    python3 src/queries.py --db data/institute.db

Every query is read-only. Run against the shipped database they produce the
numbers printed in the README.
"""

from __future__ import annotations

import argparse
import sqlite3
from pathlib import Path

QUERIES: dict[str, str] = {
    "Q01 how many students": "SELECT COUNT(*) AS n FROM students",
    "Q02 how many enrolments": "SELECT COUNT(*) AS n FROM enrolments",
    "Q03 enrolments per course": """
        SELECT c.title, COUNT(e.id) AS enrolments
        FROM courses c LEFT JOIN enrolments e ON e.course_id = c.id
        GROUP BY c.id ORDER BY enrolments DESC, c.title""",
    "Q04 revenue per course (cents)": """
        SELECT c.title, COALESCE(SUM(p.amount_cents), 0) AS revenue_cents
        FROM courses c
        LEFT JOIN enrolments e ON e.course_id = c.id
        LEFT JOIN payments p ON p.enrolment_id = e.id
        GROUP BY c.id ORDER BY revenue_cents DESC""",
    "Q05 status mix": "SELECT status, COUNT(*) AS n FROM enrolments GROUP BY status ORDER BY n DESC",
    "Q06 students with no enrolment": """
        SELECT s.full_name FROM students s
        LEFT JOIN enrolments e ON e.student_id = s.id
        WHERE e.id IS NULL ORDER BY s.full_name""",
    "Q07 busiest students": """
        SELECT s.full_name, COUNT(e.id) AS courses
        FROM students s JOIN enrolments e ON e.student_id = s.id
        GROUP BY s.id HAVING COUNT(e.id) > 1 ORDER BY courses DESC, s.full_name LIMIT 5""",
    "Q08 enrolments without a payment": """
        SELECT COUNT(*) AS n FROM enrolments e
        LEFT JOIN payments p ON p.enrolment_id = e.id
        WHERE p.id IS NULL""",
    "Q09 cancelled enrolments that still paid": """
        SELECT COUNT(*) AS n FROM enrolments e
        JOIN payments p ON p.enrolment_id = e.id
        WHERE e.status = 'cancelled'""",
    "Q10 average payment (cents)": "SELECT CAST(AVG(amount_cents) AS INTEGER) AS avg_cents FROM payments",
    "Q11 most recent five payments": """
        SELECT p.paid_on, p.amount_cents, s.full_name, c.title
        FROM payments p
        JOIN enrolments e ON e.id = p.enrolment_id
        JOIN students s ON s.id = e.student_id
        JOIN courses c ON c.id = e.course_id
        ORDER BY p.paid_on DESC, p.id DESC LIMIT 5""",
    "Q12 seats sold out": """
        SELECT c.title, c.seats, COUNT(e.id) AS taken,
               CASE WHEN COUNT(e.id) >= c.seats THEN 'full' ELSE 'open' END AS state
        FROM courses c LEFT JOIN enrolments e ON e.course_id = c.id
        GROUP BY c.id ORDER BY c.title""",
}


def run(connection: sqlite3.Connection, sql: str) -> tuple[list[str], list[tuple]]:
    cursor = connection.execute(sql)
    columns = [description[0] for description in cursor.description]
    return columns, cursor.fetchall()


def run_all(db_path: Path) -> dict[str, tuple[list[str], list[tuple]]]:
    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row
    try:
        return {name: run(connection, sql) for name, sql in QUERIES.items()}
    finally:
        connection.close()


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the twelve queries.")
    parser.add_argument("--db", type=Path, default=Path(__file__).resolve().parents[1] / "data" / "institute.db")
    args = parser.parse_args()

    results = run_all(args.db)
    for name, (columns, rows) in results.items():
        print(f"\n{name}")
        print("  " + " | ".join(columns))
        for row in rows[:5]:
            print("  " + " | ".join(str(value) for value in row))
        if len(rows) > 5:
            print(f"  ... {len(rows) - 5} more rows")
    print(f"\n{len(results)} queries ran against {args.db.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
