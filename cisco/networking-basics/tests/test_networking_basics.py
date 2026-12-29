import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from connections import decide, evaluate, load  # noqa: E402
from plan import address_table, check, topology  # noqa: E402


class PlanTests(unittest.TestCase):
    def setUp(self):
        self.design = load(ROOT / "design" / "network.json")

    def test_the_shipped_plan_passes(self):
        self.assertEqual(check(self.design), [])

    def test_twelve_addresses(self):
        self.assertEqual(len(self.design["devices"]), 12)

    def test_a_duplicate_address_is_reported(self):
        broken = json.loads(json.dumps(self.design))
        broken["devices"][2]["ip"] = broken["devices"][1]["ip"]
        self.assertTrue(any("is used by 2 devices" in problem for problem in check(broken)))

    def test_an_address_outside_its_subnet_is_reported(self):
        broken = json.loads(json.dumps(self.design))
        broken["devices"][2]["ip"] = "192.168.10.200"
        self.assertTrue(any("is outside" in problem for problem in check(broken)))

    def test_the_broadcast_address_is_reported(self):
        broken = json.loads(json.dumps(self.design))
        broken["devices"][2]["ip"] = "192.168.10.31"
        self.assertTrue(any("broadcast address" in problem for problem in check(broken)))

    def test_a_missing_gateway_device_is_reported(self):
        broken = json.loads(json.dumps(self.design))
        broken["devices"][0]["ip"] = "192.168.10.3"
        self.assertTrue(any("no device holds the gateway" in problem for problem in check(broken)))

    def test_table_and_topology_cover_every_device(self):
        table = address_table(self.design)
        tree = topology(self.design)
        for device in self.design["devices"]:
            self.assertIn(device["name"], table)
            self.assertIn(device["name"], tree)


class ConnectionTests(unittest.TestCase):
    def setUp(self):
        self.design = load(ROOT / "design" / "network.json")

    def test_all_eight_cases_match(self):
        results = evaluate(self.design)
        self.assertEqual(len(results), 8)
        self.assertEqual([r["id"] for r in results if not r["ok"]], [])

    def test_same_subnet_is_forwarded_by_the_switch(self):
        case = {"from": "workstation", "to": "nas", "port": 9999}
        self.assertEqual(decide(self.design, case), (True, "same-subnet"))

    def test_file_sharing_from_home_to_office_is_denied_by_c1(self):
        case = {"from": "laptop-home", "to": "office-lan", "port": 445}
        self.assertEqual(decide(self.design, case), (False, "C1"))

    def test_inbound_from_the_internet_is_denied(self):
        case = {"from": "wan", "to": "nas", "port": 445}
        self.assertEqual(decide(self.design, case)[0], False)

    def test_an_unknown_device_is_not_guessed(self):
        case = {"from": "ghost", "to": "nas", "port": 445}
        self.assertEqual(decide(self.design, case), (False, "unknown-source"))

    def test_a_wrong_expectation_fails_the_run(self):
        design = json.loads(json.dumps(self.design))
        design["cases"][0]["expected"] = False
        self.assertTrue(any(not r["ok"] for r in evaluate(design)))


if __name__ == "__main__":
    unittest.main()
