import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, balanced_accuracy_score, roc_auc_score


def classification_metrics(labels: pd.Series, probabilities: np.ndarray) -> dict[str, float]:
    # Ranking metrics complement the threshold-dependent score on imbalanced data.
    return {
        "roc_auc": float(roc_auc_score(labels, probabilities)),
        "average_precision": float(average_precision_score(labels, probabilities)),
        "balanced_accuracy": float(balanced_accuracy_score(labels, probabilities >= 0.5)),
    }
