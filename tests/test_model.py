from pathlib import Path

import joblib
import pandas as pd
import pytest

from src.data.preprocessing import FEATURES
from src.models.predict import load_model, predict_default
from src.models.train import train_and_evaluate


def test_model_round_trip(sample_data: pd.DataFrame, tmp_path: Path) -> None:
    model, metrics = train_and_evaluate(sample_data)
    artifact = tmp_path / "model.joblib"
    joblib.dump(model, artifact)
    record = dict.fromkeys(FEATURES, 19)
    expected_label, expected_probability = predict_default(model, record)
    label, probability = predict_default(load_model(artifact), record)
    assert label == expected_label == 1
    assert probability == pytest.approx(expected_probability)
    assert 0.5 <= probability <= 1
    assert set(metrics) == {"roc_auc", "average_precision", "balanced_accuracy"}
