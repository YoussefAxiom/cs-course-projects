import csv
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from incident import STAGES, minutes_between, walk  # noqa: E402
from make_metrics import FIELDS, generate, write  # noqa: E402
from ops import Alert, dashboard, evaluate, read_rows, summarise  # noqa: E402


def row(**over):
    base = {"minute": "2026-12-29T09:00:00+00:00", "requests": 50, "cpu_pct": 20.0,
            "mem_pct": 45.0, "disk_pct": 60.0, "latency_p95_ms": 120.0, "error_rate_pct": 0.2}
    base.update(over)
    return base


class MetricsTests(unittest.TestCase):
    def test_same_seed_same_rows(self):
        self.assertEqual(generate(10, 3), generate(10, 3))

    def test_different_seed_different_rows(self):
        self.assertNotEqual(generate(10, 3), generate(10, 4))

    def test_csv_round_trip(self):
        path = ROOT / "tests" / "_tmp.csv"
        write(generate(5, 1), path)
        try:
            rows = read_rows(path)
        finally:
            path.unlink()
        self.assertEqual(len(rows), 5)
        self.assertEqual(list(rows[0].keys()), FIELDS)

    def test_planted_incidents_are_in_the_data(self):
        rows = generate(30, 7)
        self.assertTrue(any(float(r["cpu_pct"]) > 85 for r in rows))
        self.assertTrue(any(float(r["mem_pct"]) > 90 for r in rows))
        self.assertTrue(any(float(r["error_rate_pct"]) > 5 for r in rows))


class AlertTests(unittest.TestCase):
    def test_quiet_data_raises_nothing(self):
        self.assertEqual(evaluate([row() for _ in range(6)]), [])

    def test_disk_rule_fires_above_eighty(self):
        alerts = evaluate([row(disk_pct=85.0)])
        self.assertEqual([a.rule for a in alerts], ["DISK_PRESSURE"])
        self.assertEqual(alerts[0].severity, "WARNING")

    def test_cpu_needs_three_samples_in_a_row(self):
        two = evaluate([row(cpu_pct=90.0), row(cpu_pct=91.0)])
        three = evaluate([row(cpu_pct=90.0), row(cpu_pct=91.0), row(cpu_pct=92.0)])
        self.assertEqual(two, [])
        self.assertEqual([a.rule for a in three], ["CPU_SATURATION"])

    def test_a_dip_resets_the_cpu_window(self):
        rows = [row(cpu_pct=90.0), row(cpu_pct=40.0), row(cpu_pct=92.0), row(cpu_pct=93.0)]
        self.assertEqual([a.rule for a in evaluate(rows)], [])

    def test_latency_and_errors_are_critical(self):
        alerts = evaluate([row(latency_p95_ms=900.0, error_rate_pct=7.0)])
        self.assertEqual({a.rule for a in alerts}, {"LATENCY_SLO", "ERROR_BUDGET"})
        self.assertTrue(all(a.severity == "CRITICAL" for a in alerts))

    def test_dashboard_reports_every_metric(self):
        text = dashboard([row(), row(cpu_pct=99.0)])
        for metric in ("cpu_pct", "mem_pct", "disk_pct", "latency_p95_ms", "error_rate_pct", "requests"):
            self.assertIn(metric, text)
        self.assertIn("99.0", text)

    def test_summary_counts_by_rule(self):
        alerts = [Alert("A", "CRITICAL", "t", "d"), Alert("A", "CRITICAL", "t", "d"), Alert("B", "WARNING", "t", "d")]
        text = summarise(alerts)
        self.assertIn("3 alerts (2 critical)", text)
        self.assertIn("A x2", text)


class IncidentTests(unittest.TestCase):
    def setUp(self):
        self.incident = json.loads((ROOT / "data" / "incident.json").read_text(encoding="utf-8"))

    def test_the_shipped_incident_walks(self):
        lines = walk(self.incident)
        self.assertIn("total time to review: 107 min", lines)
        for stage in STAGES:
            self.assertTrue(any(line.startswith(stage) for line in lines))

    def test_a_missing_stage_is_refused(self):
        broken = json.loads(json.dumps(self.incident))
        broken["timeline"] = [e for e in broken["timeline"] if e["stage"] != "mitigate"]
        with self.assertRaises(ValueError):
            walk(broken)

    def test_out_of_order_stages_are_refused(self):
        broken = json.loads(json.dumps(self.incident))
        broken["timeline"][1], broken["timeline"][2] = broken["timeline"][2], broken["timeline"][1]
        with self.assertRaises(ValueError):
            walk(broken)

    def test_minutes_between(self):
        self.assertEqual(minutes_between("2026-12-29T09:18:00+00:00", "2026-12-29T09:21:00+00:00"), 3)


if __name__ == "__main__":
    unittest.main()
