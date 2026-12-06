from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from src.data.ingestion import TARGET
from src.data.preprocessing import FEATURES
from src.models.evaluate import minimum_cost_threshold
from src.models.predict import load_model
from src.models.train import MODEL_COLUMNS, build_pipeline, split_indices


def test_pipeline_trains_and_probabilities_survive_round_trip(
    sample_data: pd.DataFrame, tmp_path: Path,
) -> None:
    frame = sample_data.assign(SEX=1, EDUCATION=2, MARRIAGE=1, AGE=30)
    features = frame.loc[:, list(MODEL_COLUMNS)]
    model = build_pipeline("logistic_unweighted", MODEL_COLUMNS).fit(features, frame[TARGET])
    artifact = tmp_path / "model.joblib"
    joblib.dump(model, artifact)
    probabilities = load_model(artifact).predict_proba(features)[:, 1]
    assert np.all((0 <= probabilities) & (probabilities <= 1))
    np.testing.assert_allclose(probabilities, model.predict_proba(features)[:, 1])


def test_stratified_splits_are_disjoint_and_repeatable() -> None:
    labels = pd.Series([0] * 78 + [1] * 22)
    splits = split_indices(labels)
    assert splits == split_indices(labels)
    assert [len(rows) for rows in splits.values()] == [70, 15, 15]
    assert sorted(row for rows in splits.values() for row in rows) == list(range(len(labels)))
    for rows in splits.values():
        assert abs(labels.iloc[rows].sum() - len(rows) * labels.mean()) <= 1


def test_threshold_minimizes_cost_and_handles_tied_scores() -> None:
    labels = pd.Series([0, 1, 0, 1])
    scores = np.array([0.2, 0.4, 0.4, 0.9])
    best = minimum_cost_threshold(labels, scores, missed_default_cost=5)
    assert best["threshold"] == 0.4
    assert best["total_cost"] == 1
    assert best["false_negatives"] == 0
    assert best["false_positives"] == 1


def test_dummy_predicts_only_the_majority_class(sample_data: pd.DataFrame) -> None:
    frame = sample_data.iloc[:-1]
    features = frame.loc[:, list(FEATURES)]
    model = build_pipeline("dummy", FEATURES).fit(features, frame[TARGET])
    assert set(model.predict(features)) == {0}
