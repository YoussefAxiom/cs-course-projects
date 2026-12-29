#!/usr/bin/env python3
"""Write a synthetic regression dataset.

    python3 src/make_data.py --rows 200 --seed 4 --out data/house_prices.csv

The data is invented: three features, a linear truth, and noise. The same seed
always writes the same file, which is what makes every metric in the README
reproducible.
"""

from __future__ import annotations

import argparse
import csv
import random
from pathlib import Path

TRUTH = (120.0, 45.0, -18.0, 30.0)  # intercept, then one weight per feature
FIELDS = ["size_m2", "rooms", "age_years", "price_k"]


def generate(rows: int = 200, seed: int = 4) -> list[dict]:
    rng = random.Random(seed)
    data = []
    for _ in range(rows):
        size = rng.uniform(40, 220)
        rooms = rng.randint(1, 6)
        age = rng.uniform(0, 60)
        price = TRUTH[0] + TRUTH[1] * size / 10 + TRUTH[2] * (rooms - 3) + TRUTH[3] * (30 - age) / 10
        price += rng.gauss(0, 8)          # the part no linear model can explain
        data.append({
            "size_m2": round(size, 1),
            "rooms": rooms,
            "age_years": round(age, 1),
            "price_k": round(max(price, 10.0), 2),
        })
    return data


def write(data: list[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(data)


def main() -> int:
    parser = argparse.ArgumentParser(description="Write a synthetic regression CSV.")
    parser.add_argument("--rows", type=int, default=200)
    parser.add_argument("--seed", type=int, default=4)
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parents[1] / "data" / "house_prices.csv")
    args = parser.parse_args()
    data = generate(args.rows, args.seed)
    write(data, args.out)
    print(f"wrote {len(data)} rows to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
