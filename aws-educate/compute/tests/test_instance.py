import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from instance import TRANSITIONS, Instance, InvalidTransition  # noqa: E402
from simulate import load_json, simulate  # noqa: E402


def make(**over):
    base = dict(name="test", vcpu=2, memory_gb=4, disk_gb=20, price_per_hour=1.0)
    base.update(over)
    return Instance(**base)


class InstanceTests(unittest.TestCase):
    def test_new_instance_is_pending(self):
        self.assertEqual(make().state, "pending")

    def test_start_stop_start_cycle(self):
        instance = make()
        self.assertEqual(instance.apply("start", 3600), "running")
        self.assertEqual(instance.apply("stop"), "stopped")
        self.assertEqual(instance.apply("start", 1800), "running")
        self.assertEqual(instance.running_seconds, 5400)

    def test_cost_follows_running_time_only(self):
        instance = make(price_per_hour=0.5)
        instance.apply("start", 7200)
        instance.apply("stop")
        self.assertAlmostEqual(instance.cost, 1.0)

    def test_stopping_a_pending_instance_is_refused(self):
        with self.assertRaises(InvalidTransition):
            make().apply("stop")

    def test_a_terminated_instance_cannot_restart(self):
        instance = make()
        instance.apply("start", 60)
        instance.apply("terminate")
        with self.assertRaises(InvalidTransition):
            instance.apply("start", 60)

    def test_unknown_action_is_refused(self):
        with self.assertRaises(InvalidTransition):
            make().apply("reboot")

    def test_history_records_every_move(self):
        instance = make()
        instance.apply("start", 10)
        instance.apply("stop")
        self.assertEqual(len(instance.history), 3)
        self.assertIn("start -> running", instance.history[1])

    def test_every_transition_targets_a_real_state(self):
        for allowed, result in TRANSITIONS.values():
            self.assertIn(result, ("pending", "running", "stopped", "terminated"))


class SimulateTests(unittest.TestCase):
    def test_the_shipped_configs_all_run(self):
        scenario = load_json(ROOT / "scenario.json")
        for name in ("small", "medium", "large"):
            config = load_json(ROOT / "configs" / f"{name}.json")
            instance, log = simulate(config, scenario)
            self.assertEqual(instance.state, "terminated")
            self.assertEqual(instance.running_seconds, 2700)
            self.assertIn("final state: terminated", log)

    def test_a_refused_step_is_logged_and_does_not_stop_the_run(self):
        config = load_json(ROOT / "configs" / "small.json")
        scenario = [{"action": "stop", "seconds": 0}, {"action": "start", "seconds": 60}]
        instance, log = simulate(config, scenario)
        self.assertTrue(any("REFUSED" in line for line in log))
        self.assertEqual(instance.running_seconds, 60)

    def test_the_log_is_reproducible(self):
        config = load_json(ROOT / "configs" / "medium.json")
        scenario = load_json(ROOT / "scenario.json")
        first = simulate(config, scenario)[1]
        second = simulate(json.loads(json.dumps(config)), json.loads(json.dumps(scenario)))[1]
        self.assertEqual(first, second)


if __name__ == "__main__":
    unittest.main()
