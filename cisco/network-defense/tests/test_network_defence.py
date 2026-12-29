import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from defence import REQUIRED_LAYERS, check, diagram, load  # noqa: E402
from triage import review  # noqa: E402


class DefenceTests(unittest.TestCase):
    def setUp(self):
        self.design = load(ROOT / "design" / "defence.json")

    def test_the_shipped_design_passes(self):
        self.assertEqual(check(self.design), [])

    def test_five_layers(self):
        self.assertEqual({layer["name"] for layer in self.design["layers"]}, set(REQUIRED_LAYERS))

    def test_ten_rules(self):
        self.assertEqual(len(self.design["rules"]), 10)

    def test_a_missing_layer_is_reported(self):
        broken = json.loads(json.dumps(self.design))
        broken["layers"] = [layer for layer in broken["layers"] if layer["name"] != "data"]
        self.assertTrue(any("expected the layers" in problem for problem in check(broken)))

    def test_ssh_open_from_the_guest_network_is_reported(self):
        broken = json.loads(json.dumps(self.design))
        broken["rules"][6]["allow"] = True
        self.assertTrue(any("open from guest-wifi" in problem for problem in check(broken)))

    def test_a_case_with_an_unknown_control_is_reported(self):
        broken = json.loads(json.dumps(self.design))
        broken["cases"][0]["control"] = "buy a safe"
        self.assertTrue(any("not listed in any layer" in problem for problem in check(broken)))

    def test_a_thin_reason_is_reported(self):
        broken = json.loads(json.dumps(self.design))
        broken["rules"][0]["why"] = "needed"
        self.assertTrue(any("reason is too short" in problem for problem in check(broken)))

    def test_the_diagram_shows_every_layer_and_control(self):
        text = diagram(self.design)
        for layer in self.design["layers"]:
            self.assertIn(layer["name"].upper(), text)
            for control in layer["controls"]:
                self.assertIn(control[:20], text)


class EventTests(unittest.TestCase):
    def setUp(self):
        self.events = load(ROOT / "data" / "events.json")["events"]

    def test_twenty_events(self):
        self.assertEqual(len(self.events), 20)

    def test_every_event_has_a_valid_verdict(self):
        self.assertTrue(all(row["ok"] for row in review(self.events)))

    def test_a_bad_verdict_is_caught(self):
        broken = json.loads(json.dumps(self.events))
        broken[0]["verdict"] = "maybe"
        self.assertFalse(all(row["ok"] for row in review(broken)))

    def test_every_event_names_a_layer(self):
        for event in self.events:
            self.assertIn(event["layer"], REQUIRED_LAYERS)

    def test_the_events_cover_all_three_verdicts(self):
        self.assertEqual({event["verdict"] for event in self.events}, {"allowed", "denied", "investigate"})


if __name__ == "__main__":
    unittest.main()
