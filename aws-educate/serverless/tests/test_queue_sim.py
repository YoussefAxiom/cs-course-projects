import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from queue_sim import Event, failing_handler, load_config, make_events, report, simulate  # noqa: E402


class QueueTests(unittest.TestCase):
    def setUp(self):
        self.config = load_config(ROOT / "configs" / "app.json")

    def test_ten_events_are_ten_events(self):
        events = make_events(10, 1)
        self.assertEqual(len(events), 10)
        self.assertEqual(len({event.id for event in events}), 10)

    def test_the_same_seed_makes_the_same_events(self):
        self.assertEqual(make_events(5, 7), make_events(5, 7))

    def test_nothing_is_lost_when_the_handler_works(self):
        events = make_events(10, 1)
        result = simulate(events, self.config, failing_handler(set()))
        self.assertEqual(len(result.processed), 10)
        self.assertEqual(result.dead, [])
        self.assertEqual(result.accounted_for, 10)

    def test_a_poison_message_lands_in_the_dlq(self):
        events = make_events(10, 2)
        result = simulate(events, self.config, failing_handler({"evt-04"}))
        self.assertEqual(result.dead, ["evt-04"])
        self.assertEqual(result.attempts["evt-04"], self.config["max_receive_count"])

    def test_a_flaky_handler_recovers(self):
        events = make_events(10, 3)
        result = simulate(events, self.config, failing_handler(set(), {"evt-02": 2}))
        self.assertIn("evt-02", result.processed)
        self.assertEqual(result.attempts["evt-02"], 3)

    def test_everything_failing_still_accounts_for_every_event(self):
        events = make_events(6, 4)
        result = simulate(events, self.config, failing_handler({event.id for event in events}))
        self.assertEqual(result.accounted_for, 6)
        self.assertEqual(len(result.dead), 6)

    def test_max_receive_count_of_one_kills_immediately(self):
        events = make_events(4, 5)
        result = simulate(events, dict(self.config, max_receive_count=1), failing_handler({"evt-01"}))
        self.assertEqual(result.attempts["evt-01"], 1)
        self.assertEqual(result.dead, ["evt-01"])

    def test_a_batch_bigger_than_the_queue_is_fine(self):
        events = make_events(3, 6)
        result = simulate(events, dict(self.config, batch_size=10), failing_handler(set()))
        self.assertEqual(len(result.processed), 3)

    def test_the_report_states_the_result(self):
        events = make_events(5, 1)
        result = simulate(events, self.config, failing_handler(set()))
        text = "\n".join(report(events, result, self.config))
        self.assertIn("RESULT: PASS", text)
        self.assertIn("accounted for: 5 of 5", text)

    def test_an_event_is_never_both_processed_and_dead(self):
        events = make_events(8, 8)
        result = simulate(events, self.config, failing_handler({"evt-02", "evt-06"}))
        self.assertFalse(set(result.processed) & set(result.dead))


if __name__ == "__main__":
    unittest.main()
