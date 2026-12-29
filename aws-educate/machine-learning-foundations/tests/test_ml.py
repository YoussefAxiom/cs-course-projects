import csv
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from linear import metrics, predict, split, train  # noqa: E402
from make_data import FIELDS, generate, write  # noqa: E402
from train import read_rows, run  # noqa: E402


class DataTests(unittest.TestCase):
    def test_the_same_seed_writes_the_same_rows(self):
        self.assertEqual(generate(50, 4), generate(50, 4))

    def test_a_different_seed_writes_different_rows(self):
        self.assertNotEqual(generate(50, 4), generate(50, 5))

    def test_the_csv_has_the_expected_columns(self):
        path = ROOT / "tests" / "_tmp.csv"
        write(generate(20, 1), path)
        try:
            rows = read_rows(path)
        finally:
            path.unlink()
        self.assertEqual(len(rows), 20)
        self.assertEqual(len(rows[0]), len(FIELDS))

    def test_prices_are_positive(self):
        self.assertTrue(all(row["price_k"] > 0 for row in generate(100, 2)))


class ModelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = read_rows(ROOT / "data" / "house_prices.csv")

    def test_the_split_keeps_every_row_once(self):
        train_rows, test_rows = split(self.rows, 0.25, seed=1)
        self.assertEqual(len(train_rows) + len(test_rows), len(self.rows))
        self.assertEqual(len({tuple(r) for r in train_rows}) + len({tuple(r) for r in test_rows}),
                         len({tuple(r) for r in self.rows}))

    def test_the_model_learns_something_on_the_test_split(self):
        train_rows, test_rows = split(self.rows, 0.25, seed=0)
        model = train(train_rows)
        test_metrics = metrics(model, test_rows)
        self.assertGreater(test_metrics["r2"], 0.8)

    def test_a_mean_only_model_scores_r2_zero(self):
        class MeanModel:
            """Predicts the training mean for everything: the baseline any model must beat."""

            def __init__(self, rows):
                self.value = sum(row[-1] for row in rows) / len(rows)

            def predict_one(self, features):
                return self.value

        result = metrics(MeanModel(self.rows), self.rows)
        self.assertAlmostEqual(result["r2"], 0.0, places=4)

    def test_predictions_are_finite(self):
        model = train(self.rows[:100])
        for row in self.rows[100:110]:
            self.assertTrue(abs(predict(model, row)) < 1e6)

    def test_the_run_repeats_with_the_same_seed(self):
        first = run(self.rows, seed=0)
        second = run(self.rows, seed=0)
        self.assertEqual(first, second)

    def test_a_different_seed_changes_the_split_and_the_numbers(self):
        self.assertNotEqual(run(self.rows, seed=0)["test"], run(self.rows, seed=7)["test"])

    def test_metrics_have_the_expected_keys(self):
        train_rows, test_rows = split(self.rows, 0.25, seed=0)
        result = metrics(train(train_rows), test_rows)
        self.assertEqual(set(result), {"mse", "rmse", "mae", "r2", "n"})
        self.assertAlmostEqual(result["rmse"], result["mse"] ** 0.5, places=3)


if __name__ == "__main__":
    unittest.main()
