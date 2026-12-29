import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from analyze import scan  # noqa: E402
from check_docs import check, parse_controls, parse_questions  # noqa: E402
from make_log import PLANTED, TOTAL_LINES, generate, write  # noqa: E402


class LogTests(unittest.TestCase):
    def test_exactly_three_hundred_lines(self):
        self.assertEqual(len(generate(3)), TOTAL_LINES)

    def test_the_same_seed_writes_the_same_log(self):
        self.assertEqual(generate(3), generate(3))

    def test_a_different_seed_changes_the_benign_lines(self):
        self.assertNotEqual(generate(3), generate(4))

    def test_ten_lines_carry_the_eight_events(self):
        self.assertEqual(len(PLANTED), 10)

    def test_the_planted_lines_are_where_they_say_they_are(self):
        lines = generate(3)
        for number, text in PLANTED:
            marker = text.split("{pid}")[0].split(":")[-1].strip()
            self.assertIn(marker, lines[number - 1])

    def test_writing_the_log_round_trips(self):
        path = Path(tempfile.mkdtemp()) / "log.txt"
        write(generate(1), path)
        self.assertEqual(len(path.read_text(encoding="utf-8").splitlines()), TOTAL_LINES)


class AnalysisTests(unittest.TestCase):
    def setUp(self):
        self.lines = generate(3)

    def test_eight_findings(self):
        self.assertEqual(len(scan(self.lines)), 8)

    def test_every_finding_points_at_a_real_line(self):
        for finding in scan(self.lines):
            self.assertTrue(1 <= finding.line <= len(self.lines))

    def test_the_brute_force_is_found_on_its_first_line(self):
        brute = [finding for finding in scan(self.lines) if finding.rule == "SSH-BRUTE-FORCE"]
        self.assertEqual(len(brute), 1)
        self.assertEqual(brute[0].line, 37)

    def test_the_login_after_failures_is_found(self):
        login = [finding for finding in scan(self.lines) if finding.rule == "LOGIN-AFTER-FAILURES"]
        self.assertEqual(len(login), 1)
        self.assertEqual(login[0].line, 40)

    def test_the_root_account_creation_is_high_severity(self):
        created = [finding for finding in scan(self.lines) if finding.rule == "ROOT-USER-CREATED"]
        self.assertEqual(created[0].severity, "HIGH")

    def test_a_clean_log_has_no_findings(self):
        clean = ["2026-12-28T06:00:00 systemd[1]: Started Daily apt download activities."] * 20
        self.assertEqual(scan(clean), [])

    def test_findings_are_sorted_by_line(self):
        numbers = [finding.line for finding in scan(self.lines)]
        self.assertEqual(numbers, sorted(numbers))


class DocumentTests(unittest.TestCase):
    def setUp(self):
        self.controls = parse_controls(ROOT / "docs" / "controls.md")
        self.questions = parse_questions(ROOT / "docs" / "open-questions.md")

    def test_the_shipped_documents_pass(self):
        self.assertEqual(check(self.controls, self.questions), [])

    def test_fifteen_controls_and_both_devices(self):
        self.assertEqual(len(self.controls), 15)
        self.assertEqual({row["device"] for row in self.controls}, {"laptop", "server"})

    def test_three_open_questions(self):
        self.assertEqual(len(self.questions), 3)

    def test_a_missing_control_is_reported(self):
        self.assertTrue(any("expected 15 controls" in problem for problem in check(self.controls[:-1], self.questions)))

    def test_a_short_control_is_reported(self):
        broken = [dict(row) for row in self.controls]
        broken[0]["check"] = "check it"
        self.assertTrue(any("check is too short" in problem for problem in check(broken, self.questions)))

    def test_a_statement_instead_of_a_question_is_reported(self):
        self.assertTrue(any("not written as a question" in problem
                            for problem in check(self.controls, ["this is a statement."])))


if __name__ == "__main__":
    unittest.main()
