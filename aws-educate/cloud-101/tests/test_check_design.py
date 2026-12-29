import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from check_design import REQUIRED_DECISIONS, check, layer_diagram, load  # noqa: E402


class CheckDesignTests(unittest.TestCase):
    def setUp(self):
        self.design = load(ROOT / "design" / "design.json")

    def test_the_shipped_design_passes(self):
        self.assertEqual(check(self.design), [])

    def test_missing_layer_is_reported(self):
        broken = copy.deepcopy(self.design)
        del broken["layers"]["data"]
        self.assertTrue(any("missing layers: data" in problem for problem in check(broken)))

    def test_a_service_in_a_made_up_layer_is_reported(self):
        broken = copy.deepcopy(self.design)
        broken["services"][0]["layer"] = "edge"
        problems = check(broken)
        self.assertTrue(any("is not one of" in problem for problem in problems))

    def test_a_layer_left_empty_is_reported(self):
        broken = copy.deepcopy(self.design)
        for service in broken["services"]:
            if service["layer"] == "data":
                service["layer"] = "application"
        self.assertTrue(any("layer data has no service" in problem for problem in check(broken)))

    def test_seven_services_fail_the_count(self):
        broken = copy.deepcopy(self.design)
        broken["services"].pop()
        self.assertTrue(any("expected 8 services" in problem for problem in check(broken)))

    def test_duplicate_service_name_is_reported(self):
        broken = copy.deepcopy(self.design)
        broken["services"][1]["name"] = broken["services"][0]["name"]
        self.assertTrue(any("share a name" in problem for problem in check(broken)))

    def test_a_role_without_a_boundary_is_reported(self):
        broken = copy.deepcopy(self.design)
        broken["roles"][0]["cannot"] = ""
        self.assertTrue(any("boundary is unstated" in problem for problem in check(broken)))

    def test_a_decision_without_a_reason_is_reported(self):
        broken = copy.deepcopy(self.design)
        broken["decisions"][2]["reason"] = "because"
        self.assertTrue(any("reason is missing" in problem for problem in check(broken)))

    def test_five_decisions_fail_the_count(self):
        broken = copy.deepcopy(self.design)
        broken["decisions"] = broken["decisions"][: REQUIRED_DECISIONS - 1]
        self.assertTrue(any("expected 6 decisions" in problem for problem in check(broken)))

    def test_diagram_lists_every_layer(self):
        diagram = layer_diagram(self.design)
        for layer in ("PRESENTATION", "APPLICATION", "DATA"):
            self.assertIn(layer, diagram)
        self.assertEqual(diagram.count("+"), 8)

    def test_cli_exit_codes(self):
        from check_design import main

        good = main(["check_design.py", str(ROOT / "design" / "design.json")])
        self.assertEqual(good, 0)

        broken_path = ROOT / "tests" / "_broken.json"
        broken = copy.deepcopy(self.design)
        broken["services"].pop()
        broken_path.write_text(json.dumps(broken), encoding="utf-8")
        try:
            self.assertEqual(main(["check_design.py", str(broken_path)]), 1)
        finally:
            broken_path.unlink()
        self.assertEqual(main(["check_design.py", str(ROOT / "tests" / "no-such-file.json")]), 2)


if __name__ == "__main__":
    unittest.main()
