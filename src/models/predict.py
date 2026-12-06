from collections.abc import Mapping
from pathlib import Path

import joblib
import pandas as pd
from sklearn.pipeline import Pipeline

from src.data.preprocessing import feature_frame

MODEL_PATH = Path("artifacts/model.joblib")


def load_model(path: Path) -> Pipeline:
    # Joblib deserialization is intended for artifacts from a trusted source.
    return joblib.load(path)


def predict_default(model: Pipeline, record: Mapping[str, int]) -> tuple[int, float]:
    features = feature_frame(pd.DataFrame([record]))
    probability = float(model.predict_proba(features)[0, 1])
    return int(probability >= 0.5), probability
