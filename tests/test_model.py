from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from src.data.ingestion import TARGET
from src.data.preprocessing import FEATURES, clean_dataset
from src.models.evaluate import minimum_cost_threshold
from src.models.predict import inference_frame, load_model, load_model_artifacts, predict_one
from src.models.train import CATEGORICAL, MODEL_COLUMNS, build_pipeline, split_indices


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

def test_inference_matches_training_frame_and_fitted_categories(sample_data: pd.DataFrame) -> None:
    model, _ = load_model_artifacts(Path(__file__).resolve().parents[1] / "artifacts")
    raw = sample_data.iloc[[0]].assign(SEX=2, EDUCATION=5, MARRIAGE=0, AGE=25)
    ordered = list(model.feature_names_in_)
    expected = clean_dataset(raw).loc[:, ordered]
    record = dict(reversed(list(raw.loc[:, ordered].iloc[0].items())))
    actual = inference_frame(model, record)
    pd.testing.assert_frame_equal(actual, expected)
    assert actual.columns.tolist() == ordered
    assert set(actual.dtypes.astype(str)) == {"int64"}
    encoder = model.named_steps["preprocessing"].named_transformers_["categorical"]
    assert [category.tolist() for category in encoder.categories_] == [
        [1, 2], [1, 2, 3, 4], [1, 2, 3],
    ]
    np.testing.assert_array_equal(
        encoder.transform(actual[list(CATEGORICAL)]),
        [[0, 1, 0, 0, 0, 1, 0, 0, 1]],
    )


def test_predict_one_uses_supplied_model_and_inclusive_threshold(sample_data: pd.DataFrame) -> None:
    raw = sample_data.assign(SEX=2, EDUCATION=5, MARRIAGE=0, AGE=25)
    features = clean_dataset(raw).loc[:, list(MODEL_COLUMNS)]
    model = build_pipeline("logistic_unweighted", MODEL_COLUMNS).fit(features, raw[TARGET])
    record = raw.loc[0, list(MODEL_COLUMNS)].to_dict()
    probability = float(model.predict_proba(features.iloc[[0]])[0, 1])
    assert predict_one(model, probability, record) == {
        "risk_probability": probability, "decision": "flag", "threshold": probability,
    }
    assert predict_one(model, 1.0, record)["decision"] == "no_flag"
