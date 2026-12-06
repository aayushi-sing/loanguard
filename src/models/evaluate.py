import numpy as np
import pandas as pd
from sklearn.metrics import (
    auc, average_precision_score, confusion_matrix, precision_recall_curve,
    precision_score, recall_score, roc_auc_score,
)


def classification_metrics(
    labels: pd.Series, probabilities: np.ndarray, threshold: float = 0.5,
) -> dict[str, float | int | list[list[int]]]:
    predictions = probabilities >= threshold
    matrix = confusion_matrix(labels, predictions, labels=[0, 1])
    _, false_positives, false_negatives, _ = matrix.ravel()
    precision_curve, recall_curve, _ = precision_recall_curve(labels, probabilities)
    return {
        "precision": float(precision_score(labels, predictions, zero_division=0)),
        "recall": float(recall_score(labels, predictions, zero_division=0)),
        "roc_auc": float(roc_auc_score(labels, probabilities)),
        "pr_auc": float(auc(recall_curve, precision_curve)),
        "average_precision": float(average_precision_score(labels, probabilities)),
        "confusion_matrix": matrix.tolist(),
        "false_negatives": int(false_negatives),
        "false_positives": int(false_positives),
    }


def minimum_cost_threshold(
    labels: pd.Series, probabilities: np.ndarray, missed_default_cost: int,
) -> dict[str, float | int]:
    # Tied scores must move together. Evaluate one cutoff per distinct score,
    # plus a cutoff just above the maximum for the "flag nobody" option.
    order = np.argsort(-probabilities)
    scores = probabilities[order]
    positive = labels.to_numpy()[order]
    ends = np.flatnonzero(np.r_[scores[1:] != scores[:-1], True])
    true_positives = np.r_[0, positive.cumsum()[ends]]
    false_positives = np.r_[0, ends + 1] - true_positives
    false_negatives = positive.sum() - true_positives
    costs = missed_default_cost * false_negatives + false_positives
    thresholds = np.r_[np.nextafter(scores[0], np.inf), scores[ends]]
    # argmin takes the first tie, which is the highest cutoff and fewest alerts.
    best = int(costs.argmin())
    return {
        "missed_default_cost": missed_default_cost,
        "threshold": float(thresholds[best]),
        "total_cost": int(costs[best]),
        "false_negatives": int(false_negatives[best]),
        "false_positives": int(false_positives[best]),
    }
