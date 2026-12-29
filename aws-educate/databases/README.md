# Getting Started with Databases — a local database with generated data

A real database file with four related tables, generated data, twelve queries that answer real questions, and a backup-and-restore test that compares the data before and after instead of trusting that it worked.

## What is in the box

| file | what it is |
| --- | --- |
| `src/schema.sql` | four tables with primary keys, foreign keys, checks and two indexes |
| `src/build_db.py` | builds the database and fills it with generated data from a seed |
| `src/queries.py` | the twelve queries, each with a name, run and printed |
| `src/backup.py` | backs up, deletes the original on purpose, restores, and compares a fingerprint |
| `tests/test_databases.py` | 9 tests |

The database file is not committed: `python3 src/build_db.py` rebuilds it byte-for-byte from the seed.

## Run it

```bash
python3 src/build_db.py          # 40 students, 4 courses, 83 enrolments, 76 payments
python3 src/queries.py           # the twelve queries
python3 src/backup.py            # restore test
```

Real output from the restore test:

```
fingerprint before: 109b8d815afd261de5382a3e4fe6906ddfdafa4a981533c0631afce6905623d1
fingerprint after:  109b8d815afd261de5382a3e4fe6906ddfdafa4a981533c0631afce6905623d1
RESULT: PASS - the restored database is byte-for-byte the same data
```

## The twelve queries

Counting students and enrolments, enrolments and revenue per course, the status mix, students with no enrolment, the busiest students, enrolments with no payment, cancelled enrolments that still paid, the average payment, the five most recent payments, and which courses are full.

They are not twelve variations of `SELECT *`. `Q04` joins three tables to turn payments into revenue per course, `Q06` is an anti-join for students who never enrolled, `Q08` and `Q09` are the two questions a finance person actually asks, and `Q12` uses a `CASE` to say whether a course is full.

## What this project taught

- Constraints are the cheapest bug report. `UNIQUE (student_id, course_id)` makes a double enrolment impossible, and `CHECK (status IN (...))` makes a typo in a status impossible, without a single line of application code.
- A backup is only real once a restore has been compared. Hashing every row before and after is three lines and removes the doubt.
- Generated data with a seed means the README numbers are reproducible by anyone, which is what makes them worth writing down.

## Tests

```bash
python3 -m unittest discover -s tests    # 9 tests
```

## Requirements

Python 3.10 or newer. `sqlite3` ships with Python, so nothing to install.

## Interview question

**Your backup test deletes the original database on purpose. Why?**

Because a backup that has never been restored is a hope. If the original file is still there, a restore that silently does nothing looks exactly like a successful restore. Deleting it first removes that ambiguity: either the data comes back from the backup or the test fails, and the fingerprint comparison afterwards proves the content, not just the file's existence.
