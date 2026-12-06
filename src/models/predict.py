import json
from collections.abc import Mapping
from pathlib import Path
from typing import Literal, TypedDict

import joblib
import pandas as pd
from sklearn.pipeline import Pipeline

from src.data.preprocessing import clean_demographics

MODEL_PATH = Path("artifacts/model.joblib")


class PredictionResult(TypedDict):
    risk_probability: float
    decision: Literal["flag", "no_flag"]
    threshold: float


def load_model(path: Path) -> Pipeline:
    # Joblib deserialization is intended for artifacts from a trusted source.
    return joblib.load(path)


def load_model_artifacts(artifact_dir: Path) -> tuple[Pipeline, float]:
    metadata = json.loads((artifact_dir / "threshold.json").read_text(encoding="utf-8"))
    model = load_model(artifact_dir / MODEL_PATH.name)
    threshold = metadata["threshold"]
    if type(threshold) not in (int, float) or not 0 <= threshold <= 1:
        raise ValueError("The saved decision threshold must be a number between 0 and 1.")
    if metadata["features"] != list(model.feature_names_in_) or metadata["comparison"] != ">=":
        raise ValueError("The saved threshold metadata does not match the model input contract.")
    return model, float(threshold)


def inference_frame(model: Pipeline, record: Mapping[str, int]) -> pd.DataFrame:
    columns = list(model.feature_names_in_)
    # Match the processed training data, regardless of the request's key order.
    frame = pd.DataFrame([[record[column] for column in columns]], columns=columns, dtype="int64")
    return clean_demographics(frame)


def predict_one(model: Pipeline, threshold: float, record: Mapping[str, int]) -> PredictionResult:
    probability = float(model.predict_proba(inference_frame(model, record))[0, 1])
    return {
        "risk_probability": probability,
        "decision": "flag" if probability >= threshold else "no_flag",
        "threshold": threshold,
    }
