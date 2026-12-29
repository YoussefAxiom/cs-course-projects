import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from cidr import Block, split  # noqa: E402
from check_design import check, diagram, rule_table  # noqa: E402
from evaluate import decide, evaluate, load  # noqa: E402


class CidrTests(unittest.TestCase):
    def test_usable_range_of_a_slash_24(self):
        block = Block("10.0.1.0/24")
        self.assertEqual(block.first_usable, "10.0.1.1")
        self.assertEqual(block.last_usable, "10.0.1.254")
        self.assertEqual(block.usable_hosts, 254)

    def test_a_block_inside_another_is_detected(self):
        self.assertTrue(Block("10.0.0.0/16").contains(Block("10.0.2.0/24")))

    def test_overlap_between_neighbours(self):
        self.assertFalse(Block("10.0.1.0/24").overlaps(Block("10.0.2.0/24")))
        self.assertTrue(Block("10.0.0.0/23").overlaps(Block("10.0.1.0/24")))

    def test_split_gives_two_halves(self):
        halves = split(Block("10.0.0.0/16"), 17)
        self.assertEqual([block.cidr for block in halves], ["10.0.0.0/17", "10.0.128.0/17"])

    def test_split_refuses_a_shorter_prefix(self):
        with self.assertRaises(ValueError):
            split(Block("10.0.0.0/16"), 16)

    def test_a_non_network_address_is_rejected(self):
        with self.assertRaises(ValueError):
            Block("10.0.1.5/24")


class DesignTests(unittest.TestCase):
    def setUp(self):
        self.design = load(ROOT / "design" / "vpc.json")

    def test_the_shipped_design_passes(self):
        self.assertEqual(check(self.design), [])

    def test_a_subnet_outside_the_vpc_is_reported(self):
        broken = json.loads(json.dumps(self.design))
        broken["subnets"][0]["cidr"] = "10.1.0.0/24"
        self.assertTrue(any("outside the VPC" in problem for problem in check(broken)))

    def test_overlapping_subnets_are_reported(self):
        broken = json.loads(json.dumps(self.design))
        broken["subnets"][1]["cidr"] = "10.0.1.0/25"
        self.assertTrue(any("overlap" in problem for problem in check(broken)))

    def test_ssh_open_to_the_world_is_reported(self):
        broken = json.loads(json.dumps(self.design))
        broken["rules"][3]["allow"] = True
        self.assertTrue(any("open to the world" in problem for problem in check(broken)))

    def test_a_rule_without_a_reason_is_reported(self):
        broken = json.loads(json.dumps(self.design))
        broken["rules"][0]["why"] = "needed"
        self.assertTrue(any("needs a reason" in problem for problem in check(broken)))

    def test_a_bad_port_is_reported(self):
        broken = json.loads(json.dumps(self.design))
        broken["rules"][0]["port"] = 70000
        self.assertTrue(any("not a port number" in problem for problem in check(broken)))

    def test_diagram_and_table_cover_every_row(self):
        self.assertIn("10.0.1.0/24", diagram(self.design))
        table = rule_table(self.design)
        for rule in self.design["rules"]:
            self.assertIn(rule["id"], table)


class CaseTests(unittest.TestCase):
    def setUp(self):
        self.design = load(ROOT / "design" / "vpc.json")
        self.cases = load(ROOT / "design" / "cases.json")

    def test_all_ten_cases_match(self):
        results = evaluate(self.design, self.cases)
        self.assertEqual(len(results), 10)
        self.assertEqual([r["id"] for r in results if not r["ok"]], [])

    def test_https_from_the_internet_is_allowed_by_r1(self):
        self.assertEqual(decide(self.design, "203.0.113.9", 443), (True, "R1"))

    def test_order_matters_a_narrow_allow_beats_the_broad_deny(self):
        self.assertEqual(decide(self.design, "10.0.1.5", 22), (True, "R3"))

    def test_ssh_from_the_internet_is_denied_by_r4(self):
        self.assertEqual(decide(self.design, "198.51.100.4", 22), (False, "R4"))

    def test_a_port_nobody_opened_is_denied(self):
        self.assertEqual(decide(self.design, "203.0.113.9", 3306), (False, "-"))

    def test_a_wrong_expectation_fails_the_run(self):
        broken_cases = json.loads(json.dumps(self.cases))
        broken_cases[0]["expected"] = False
        self.assertTrue(any(not r["ok"] for r in evaluate(self.design, broken_cases)))


if __name__ == "__main__":
    unittest.main()
