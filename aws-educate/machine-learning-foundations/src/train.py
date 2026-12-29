#!/usr/bin/env python3
"""Train the linear model, print the metrics, and prove the run repeats.

    python3 src/make_data.py
    python3 src/train.py
    python3 src/train.py --check-reproducible

The last command trains twice and compares every weight and metric, because
"the same seed gives the same number" is a claim worth testing rather than
asserting in a README.
"""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

from linear import metrics, split, train


def read_rows(path: Path) -> list[list[float]]:
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        return [[float(row[field]) for field in reader.fieldnames] for row in reader]


def run(rows: list[list[float]], seed: int = 0) -> dict:
    train_rows, test_rows = split(rows, test_fraction=0.25, seed=seed)
    model = train(train_rows)
    return {
        "seed": seed,
        "train": metrics(model, train_rows),
        "test": metrics(model, test_rows),
        "weights": [round(weight, 6) for weight in model.weights],
        "bias": round(model.bias, 6),
    }


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description="Train and evaluate the linear model.")
    parser.add_argument("--csv", type=Path, default=root / "data" / "house_prices.csv")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--check-reproducible", action="store_true")
    parser.add_argument("--save", type=Path, help="write the result as JSON")
    args = parser.parse_args()

    rows = read_rows(args.csv)
    result = run(rows, args.seed)

    print(f"rows: {len(rows)}   train {result['train']['n']}   test {result['test']['n']}   seed {result['seed']}")
    print(f"{'split':<7}{'mse':>10}{'rmse':>10}{'mae':>10}{'r2':>10}")
    for name in ("train", "test"):
        split_metrics = result[name]
        print(f"{name:<7}{split_metrics['mse']:>10}{split_metrics['rmse']:>10}{split_metrics['mae']:>10}{split_metrics['r2']:>10}")
    print(f"weights (standardised): {result['weights']}  bias {result['bias']}")

    if args.check_reproducible:
        again = run(read_rows(args.csv), args.seed)
        same = again == result
        print()
        print("reproducible:", "YES - same seed, same weights, same metrics" if same else "NO")
        if not same:
            return 1

    if args.save:
        args.save.write_text(json.dumps(result, indent=2), encoding="utf-8")
        print(f"saved {args.save}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
