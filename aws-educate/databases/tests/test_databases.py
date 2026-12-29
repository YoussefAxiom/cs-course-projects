import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from backup import TABLES, backup_and_restore, fingerprint  # noqa: E402
from build_db import build  # noqa: E402
from queries import QUERIES, run_all  # noqa: E402


class DatabaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.db = Path(cls.tmp.name) / "test.db"
        cls.counts = build(cls.db, students=25, seed=3)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_four_tables_exist(self):
        connection = sqlite3.connect(self.db)
        names = {row[0] for row in connection.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        connection.close()
        for table in TABLES:
            self.assertIn(table, names)

    def test_the_seed_is_repeatable(self):
        other = Path(self.tmp.name) / "again.db"
        counts = build(other, students=25, seed=3)
        self.assertEqual(counts, self.counts)
        self.assertEqual(fingerprint(other), fingerprint(self.db))

    def test_a_different_seed_gives_different_rows(self):
        other = Path(self.tmp.name) / "other.db"
        build(other, students=25, seed=4)
        self.assertNotEqual(fingerprint(other), fingerprint(self.db))

    def test_foreign_keys_are_enforced(self):
        connection = sqlite3.connect(self.db)
        connection.execute("PRAGMA foreign_keys = ON")
        with self.assertRaises(sqlite3.IntegrityError):
            connection.execute(
                "INSERT INTO enrolments (student_id, course_id, enrolled_on, status) VALUES (9999, 1, '2026-10-01', 'active')"
            )
        connection.close()

    def test_a_student_cannot_enrol_twice_in_one_course(self):
        connection = sqlite3.connect(self.db)
        row = connection.execute("SELECT student_id, course_id FROM enrolments LIMIT 1").fetchone()
        with self.assertRaises(sqlite3.IntegrityError):
            connection.execute(
                "INSERT INTO enrolments (student_id, course_id, enrolled_on, status) VALUES (?, ?, '2026-10-01', 'active')",
                row,
            )
        connection.close()

    def test_all_twelve_queries_run(self):
        self.assertEqual(len(QUERIES), 12)
        results = run_all(self.db)
        self.assertEqual(len(results), 12)
        for name, (columns, _rows) in results.items():
            self.assertTrue(columns, f"{name} returned no columns")

    def test_revenue_query_matches_the_payments_table(self):
        connection = sqlite3.connect(self.db)
        total_payments = connection.execute("SELECT COALESCE(SUM(amount_cents), 0) FROM payments").fetchone()[0]
        connection.close()
        _columns, rows = run_all(self.db)["Q04 revenue per course (cents)"]
        self.assertEqual(sum(row[1] for row in rows), total_payments)

    def test_every_enrolment_has_a_status_from_the_allowed_set(self):
        connection = sqlite3.connect(self.db)
        statuses = {row[0] for row in connection.execute("SELECT DISTINCT status FROM enrolments")}
        connection.close()
        self.assertTrue(statuses <= {"active", "cancelled", "completed"})

    def test_restore_returns_identical_data(self):
        work = Path(self.tmp.name) / "restore.db"
        build(work, students=15, seed=9)
        result = backup_and_restore(work)
        self.assertTrue(result["identical"])
        self.assertEqual(result["before"], result["after"])


if __name__ == "__main__":
    unittest.main()
