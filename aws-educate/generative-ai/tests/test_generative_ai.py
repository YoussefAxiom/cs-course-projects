import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from check_prompts import check, coverage, load, render  # noqa: E402
from evaluate import score  # noqa: E402


class NotebookTests(unittest.TestCase):
    def setUp(self):
        self.notebook = load(ROOT / "prompts" / "prompts.json")

    def test_the_shipped_notebook_passes(self):
        self.assertEqual(check(self.notebook), [])

    def test_five_prompts_fail_the_count(self):
        broken = json.loads(json.dumps(self.notebook))
        broken["prompts"].pop()
        self.assertTrue(any("expected 6 prompts" in problem for problem in check(broken)))

    def test_a_prompt_without_criteria_is_reported(self):
        broken = json.loads(json.dumps(self.notebook))
        broken["prompts"][0]["criteria"] = ["one criterion"]
        self.assertTrue(any("at least 2 evaluation criteria" in problem for problem in check(broken)))

    def test_a_prompt_without_risks_is_reported(self):
        broken = json.loads(json.dumps(self.notebook))
        broken["prompts"][1]["risks"] = []
        self.assertTrue(any("at least 1 named risk" in problem for problem in check(broken)))

    def test_a_claimed_model_output_is_refused(self):
        broken = json.loads(json.dumps(self.notebook))
        broken["prompts"][2]["bad_output"] = "Output: the model said the code is wrong"
        self.assertTrue(any("claims a real model output" in problem for problem in check(broken)))

    def test_duplicate_ids_are_reported(self):
        broken = json.loads(json.dumps(self.notebook))
        broken["prompts"][1]["id"] = broken["prompts"][0]["id"]
        self.assertTrue(any("share an id" in problem for problem in check(broken)))

    def test_coverage_lists_every_prompt(self):
        text = coverage(self.notebook)
        for prompt in self.notebook["prompts"]:
            self.assertIn(prompt["id"], text)

    def test_render_writes_all_six_sections(self):
        text = render(self.notebook)
        self.assertEqual(text.count("## P"), 6)
        self.assertIn("**How an answer would be judged**", text)
        self.assertIn("**What a bad answer looks like:**", text)


class EvaluationTests(unittest.TestCase):
    def setUp(self):
        self.notebook = load(ROOT / "prompts" / "prompts.json")

    def test_nothing_is_scored_until_a_person_marks_it(self):
        result = score(self.notebook, [])
        self.assertEqual(result["evaluated"], 0)
        self.assertEqual(result["of"], 6)

    def test_a_complete_pass_is_counted(self):
        prompt = self.notebook["prompts"][0]
        marks = {criterion: True for criterion in prompt["criteria"]}
        result = score(self.notebook, [{"id": prompt["id"], "marks": marks}])
        self.assertEqual(result["evaluated"], 1)
        self.assertEqual(result["passed"], 1)

    def test_a_partial_mark_is_not_a_pass(self):
        prompt = self.notebook["prompts"][0]
        marks = {criterion: True for criterion in prompt["criteria"]}
        marks[prompt["criteria"][0]] = False
        result = score(self.notebook, [{"id": prompt["id"], "marks": marks}])
        self.assertEqual(result["evaluated"], 1)
        self.assertEqual(result["passed"], 0)

    def test_missing_marks_are_reported_not_guessed(self):
        prompt = self.notebook["prompts"][0]
        result = score(self.notebook, [{"id": prompt["id"], "marks": {}}])
        self.assertEqual(result["evaluated"], 0)
        self.assertIn("missing", result["rows"][0]["status"])

    def test_an_unknown_prompt_id_is_reported(self):
        result = score(self.notebook, [{"id": "P99", "marks": {}}])
        self.assertEqual(result["rows"][0]["status"], "unknown prompt")


if __name__ == "__main__":
    unittest.main()
