from pathlib import Path

import joblib
import pandas as pd
from fastapi.testclient import TestClient

from api.main import create_app
from api.schemas import CreditCardRecord
from src.data.preprocessing import FEATURES
from src.models.train import train_and_evaluate


def test_prediction_and_validation(sample_data: pd.DataFrame, tmp_path: Path) -> None:
    assert tuple(CreditCardRecord.model_fields) == FEATURES
    model, _ = train_and_evaluate(sample_data)
    path = tmp_path / "model.joblib"
    joblib.dump(model, path)
    with TestClient(create_app(path)) as client:
        assert client.get("/health").json() == {"model_loaded": True}
        record = dict.fromkeys(FEATURES, 19)
        response = client.post("/predict", json=record)
        assert response.status_code == 200
        assert response.json()["predicted_default"] == 1
        assert 0.5 <= response.json()["default_probability"] <= 1
        assert client.post("/predict", json={}).status_code == 422
        assert client.post("/predict", json={**record, "ID": 1}).status_code == 422


def test_missing_model_returns_503(tmp_path: Path) -> None:
    with TestClient(create_app(tmp_path / "missing.joblib")) as client:
        assert client.get("/health").json() == {"model_loaded": False}
        assert client.post("/predict", json=dict.fromkeys(FEATURES, 19)).status_code == 503
