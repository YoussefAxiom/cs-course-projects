#!/usr/bin/env python3
"""Create the database and fill it with generated, repeatable data.

    python3 src/build_db.py --out data/institute.db --students 40 --seed 11

The same seed always produces the same rows, so every number in the README can
be reproduced on another machine.
"""

from __future__ import annotations

import argparse
import random
import sqlite3
from datetime import date, timedelta
from pathlib import Path

COURSES = [
    ("Intro to Cloud", 12_000, 30),
    ("Linux Basics", 8_000, 40),
    ("SQL for Beginners", 10_000, 35),
    ("Python for Data", 15_000, 25),
]

FIRST = ["Amina", "Bilal", "Dina", "Eslam", "Farida", "Hassan", "Iman", "Karim",
         "Layla", "Mostafa", "Nada", "Omar", "Rania", "Samer", "Tarek", "Yasmin"]
LAST = ["Abdelaziz", "Fahmy", "Gaber", "Hosny", "Ibrahim", "Kamal", "Lotfy",
        "Mahgoub", "Nabil", "Rashad"]


def build(path: Path, students: int = 40, seed: int = 11) -> dict:
    schema = (Path(__file__).resolve().parent / "schema.sql").read_text(encoding="utf-8")
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        path.unlink()

    rng = random.Random(seed)
    connection = sqlite3.connect(path)
    connection.executescript(schema)

    for index, (title, price, seats) in enumerate(COURSES, start=1):
        connection.execute("INSERT INTO courses (id, title, price_cents, seats) VALUES (?, ?, ?, ?)",
                           (index, title, price, seats))

    start = date(2026, 9, 1)
    for index in range(1, students + 1):
        name = f"{rng.choice(FIRST)} {rng.choice(LAST)}"
        email = f"student{index:03d}@example.com"
        joined = start + timedelta(days=rng.randint(0, 90))
        connection.execute("INSERT INTO students (id, full_name, email, joined_on) VALUES (?, ?, ?, ?)",
                           (index, name, email, joined.isoformat()))

    enrolment_id = 0
    payment_id = 0
    for student_id in range(1, students + 1):
        for course_id in rng.sample(range(1, len(COURSES) + 1), k=rng.randint(1, 3)):
            enrolment_id += 1
            status = rng.choices(["active", "completed", "cancelled"], weights=[5, 3, 1])[0]
            enrolled = start + timedelta(days=rng.randint(0, 100))
            connection.execute(
                "INSERT INTO enrolments (id, student_id, course_id, enrolled_on, status) VALUES (?, ?, ?, ?, ?)",
                (enrolment_id, student_id, course_id, enrolled.isoformat(), status),
            )
            if status != "cancelled" or rng.random() < 0.5:
                payment_id += 1
                price = COURSES[course_id - 1][1]
                discount = rng.choice([0, 0, 0, 1000, 2500])
                connection.execute(
                    "INSERT INTO payments (id, enrolment_id, amount_cents, paid_on) VALUES (?, ?, ?, ?)",
                    (payment_id, enrolment_id, max(price - discount, 0), (enrolled + timedelta(days=1)).isoformat()),
                )

    connection.commit()
    counts = {table: connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
              for table in ("students", "courses", "enrolments", "payments")}
    connection.close()
    return counts


def main() -> int:
    parser = argparse.ArgumentParser(description="Build the institute database.")
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parents[1] / "data" / "institute.db")
    parser.add_argument("--students", type=int, default=40)
    parser.add_argument("--seed", type=int, default=11)
    args = parser.parse_args()
    counts = build(args.out, args.students, args.seed)
    print(f"built {args.out}")
    for table, count in counts.items():
        print(f"  {table:<11} {count} rows")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
