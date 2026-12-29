"""A linear regression trained with plain gradient descent, in the standard library."""

from __future__ import annotations

import random
from dataclasses import dataclass


@dataclass
class Model:
    weights: list[float]
    bias: float
    mean: list[float]
    std: list[float]

    def predict_one(self, features: list[float]) -> float:
        total = self.bias
        for weight, value, mean, std in zip(self.weights, features, self.mean, self.std):
            total += weight * ((value - mean) / std)
        return total


def split(rows: list[list[float]], test_fraction: float = 0.25, seed: int = 0) -> tuple[list, list]:
    shuffled = list(rows)
    random.Random(seed).shuffle(shuffled)
    cut = int(len(shuffled) * (1 - test_fraction))
    return shuffled[:cut], shuffled[cut:]


def standardise(train: list[list[float]]) -> tuple[list[float], list[float]]:
    columns = list(zip(*[[row[0] for row in train]]))  # placeholder to keep typing simple
    count = len(train)
    features = len(train[0]) - 1
    means, stds = [], []
    for index in range(features):
        values = [row[index] for row in train]
        mean = sum(values) / count
        variance = sum((value - mean) ** 2 for value in values) / count
        means.append(mean)
        stds.append(variance ** 0.5 or 1.0)
    return means, stds


def train(rows: list[list[float]], epochs: int = 400, learning_rate: float = 0.1) -> Model:
    """rows: [feature..., target]."""
    means, stds = standardise(rows)
    features = len(means)
    weights = [0.0] * features
    bias = 0.0
    count = len(rows)

    for _ in range(epochs):
        grad_w = [0.0] * features
        grad_b = 0.0
        for row in rows:
            prediction = bias + sum(
                weight * ((row[index] - means[index]) / stds[index]) for index, weight in enumerate(weights)
            )
            error = prediction - row[-1]
            grad_b += error / count
            for index in range(features):
                grad_w[index] += error * ((row[index] - means[index]) / stds[index]) / count
        bias -= learning_rate * grad_b
        for index in range(features):
            weights[index] -= learning_rate * grad_w[index]

    return Model(weights=weights, bias=bias, mean=means, std=stds)


def predict(model: Model, row: list[float]) -> float:
    return model.predict_one(row[:-1])


def metrics(model: Model, rows: list[list[float]]) -> dict:
    predictions = [predict(model, row) for row in rows]
    actuals = [row[-1] for row in rows]
    count = len(rows)
    mse = sum((a - p) ** 2 for a, p in zip(actuals, predictions)) / count
    mae = sum(abs(a - p) for a, p in zip(actuals, predictions)) / count
    mean_actual = sum(actuals) / count
    total_variance = sum((a - mean_actual) ** 2 for a in actuals)
    residual = sum((a - p) ** 2 for a, p in zip(actuals, predictions))
    r2 = 1 - residual / total_variance if total_variance else 0.0
    return {
        "mse": round(mse, 4),
        "rmse": round(mse ** 0.5, 4),
        "mae": round(mae, 4),
        "r2": round(r2, 4),
        "n": count,
    }
