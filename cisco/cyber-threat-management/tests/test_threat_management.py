import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from check_policy import REQUIRED_SECTIONS, check as check_policy  # noqa: E402
from response import REQUIRED_EVIDENCE, STAGES, check as check_response, load  # noqa: E402
from risk import band, check as check_risks, scored  # noqa: E402


class RiskTests(unittest.TestCase):
    def setUp(self):
        self.risks = load(ROOT / "data" / "risks.json")["risks"]

    def test_the_shipped_register_passes(self):
        self.assertEqual(check_risks(self.risks), [])

    def test_five_risks(self):
        self.assertEqual(len(self.risks), 5)

    def test_scores_are_likelihood_times_impact(self):
        for row in scored(self.risks):
            self.assertEqual(row["score"], row["likelihood"] * row["impact"])

    def test_the_register_is_ranked_highest_first(self):
        scores = [row["score"] for row in scored(self.risks)]
        self.assertEqual(scores, sorted(scores, reverse=True))

    def test_bands(self):
        self.assertEqual(band(25), "critical")
        self.assertEqual(band(20), "critical")
        self.assertEqual(band(15), "high")
        self.assertEqual(band(8), "medium")
        self.assertEqual(band(4), "low")

    def test_an_out_of_range_likelihood_is_reported(self):
        broken = json.loads(json.dumps(self.risks))
        broken[0]["likelihood"] = 9
        self.assertTrue(any("must be 1-5" in problem for problem in check_risks(broken)))

    def test_a_risk_without_an_owner_is_reported(self):
        broken = json.loads(json.dumps(self.risks))
        broken[1]["owner"] = "nobody"
        self.assertTrue(any("is not one of the three roles" in problem for problem in check_risks(broken)))

    def test_a_thin_control_is_reported(self):
        broken = json.loads(json.dumps(self.risks))
        broken[2]["control"] = "be careful"
        self.assertTrue(any("control is too short" in problem for problem in check_risks(broken)))


class ResponseTests(unittest.TestCase):
    def setUp(self):
        self.response = load(ROOT / "data" / "response.json")

    def test_the_shipped_response_passes(self):
        self.assertEqual(check_response(self.response), [])

    def test_five_stages_in_order(self):
        self.assertEqual([stage["stage"] for stage in self.response["stages"]], list(STAGES))

    def test_five_pieces_of_evidence(self):
        self.assertEqual(len([s for s in self.response["stages"] if s["evidence"]]), REQUIRED_EVIDENCE)

    def test_out_of_order_stages_are_reported(self):
        broken = json.loads(json.dumps(self.response))
        broken["stages"][0], broken["stages"][1] = broken["stages"][1], broken["stages"][0]
        self.assertTrue(any("in order" in problem for problem in check_response(broken)))

    def test_a_stage_without_evidence_is_reported(self):
        broken = json.loads(json.dumps(self.response))
        broken["stages"][2]["evidence"] = ""
        self.assertTrue(any("no evidence is preserved" in problem for problem in check_response(broken)))


class PolicyTests(unittest.TestCase):
    def setUp(self):
        self.text = (ROOT / "docs" / "policy.md").read_text(encoding="utf-8")

    def test_the_shipped_policy_passes(self):
        self.assertEqual(check_policy(self.text), [])

    def test_every_required_section_is_present(self):
        for section in REQUIRED_SECTIONS:
            self.assertIn(f"## ", self.text)
            self.assertIn(section, self.text.lower())

    def test_a_missing_section_is_reported(self):
        broken = "\n".join(
            line for line in self.text.splitlines()
            if not (line.startswith("## ") and "roles" in line.lower())
        )
        self.assertTrue(any("missing section: roles" in problem for problem in check_policy(broken)))

    def test_a_policy_without_the_exclusion_is_reported(self):
        broken = self.text.replace("2.4", "2.5")
        self.assertTrue(any("2.4" in problem for problem in check_policy(broken)))


if __name__ == "__main__":
    unittest.main()
