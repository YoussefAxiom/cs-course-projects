# Machine Learning Foundations — a local training and evaluation pipeline

A synthetic dataset, a linear regression trained with gradient descent in plain Python, an honest train/test split, and a reproducibility check that trains twice and compares every weight and every metric.

## What is in the box

| file | what it is |
| --- | --- |
| `src/make_data.py` | writes the synthetic CSV: three features, a linear truth, and noise, all from a seed |
| `src/linear.py` | standardisation, gradient descent, prediction, and the metrics (MSE, RMSE, MAE, R²) |
| `src/train.py` | trains, prints the metrics, and can prove the run repeats |
| `data/house_prices.csv` | 200 rows, generated with seed 4 |
| `tests/test_ml.py` | 11 tests |

## Run it

```bash
python3 src/make_data.py
python3 src/train.py --check-reproducible
```

Real output:

```
rows: 200   train 150   test 50   seed 0
split         mse      rmse       mae        r2
train     59.3914    7.7066    6.3731     0.999
test      77.3434    8.7945    7.0241    0.9988
weights (standardised): [237.701104, -30.173634, -52.468802]  bias 663.7798

reproducible: YES - same seed, same weights, same metrics
```

## What is actually being measured

The data comes from a linear rule plus Gaussian noise, so a linear model should recover it: the test R² is 0.9988, and the error that remains is the noise that was added on purpose. A model that predicts the mean would score R² 0, and there is a test that pins that baseline down, so "better than nothing" is measured rather than assumed.

Standardising the features before gradient descent is not decoration: without it the learning rate that works for `size_m2` (40 to 220) makes `rooms` (1 to 6) move far too slowly.

## What this project taught

- A metric is only meaningful next to a baseline. R² 0.9988 sounds impressive until you know the data is linear and the remaining error is the noise the generator added.
- Reproducibility is a test, not a promise: `--check-reproducible` trains twice and compares, and it fails the run when the two disagree.
- Standardising features is the difference between gradient descent converging and gradient descent crawling.

## Tests

```bash
python3 -m unittest discover -s tests    # 11 tests
```

## Requirements

Python 3.10 or newer. Standard library only: no numpy, no scikit-learn.

## Interview question

**Why train twice and compare every weight?**

To prove the run is reproducible. Gradient descent with a fixed seed should produce identical weights; if it does not, something is reading time, iteration order or randomness that is not seeded, and any result from that pipeline is unrepeatable. Comparing metrics alone would hide small differences that grow into different conclusions on a rerun.
