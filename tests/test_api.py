from pathlib import Path
from shutil import copy2
from typing import Iterator

import pytest
from fastapi.testclient import TestClient

from api.main import create_app

ARTIFACT_DIR = Path(__file__).resolve().parents[1] / "artifacts"
DISCLAIMER = (
    "Portfolio demo on credit card default data. Not for real lending decisions. "
    "The threshold reflects an assumed 5:1 cost of a missed default versus a false alert "
    "in this experiment, not a universal risk boundary."
)


@pytest.fixture
def record() -> dict[str, int]:
    return {
        "LIMIT_BAL": 20000,
        **dict.fromkeys(("PAY_0", "PAY_2", "PAY_3", "PAY_4", "PAY_5", "PAY_6"), 0),
        **{f"BILL_AMT{i}": -100 for i in range(1, 7)},
        **{f"PAY_AMT{i}": 0 for i in range(1, 7)},
        "SEX": 2, "EDUCATION": 5, "MARRIAGE": 0, "AGE": 25,
    }


@pytest.fixture
def client() -> Iterator[TestClient]:
    with TestClient(create_app(ARTIFACT_DIR)) as active:
        yield active


def test_prediction_and_health(client: TestClient, record: dict[str, int]) -> None:
    response = client.post("/predict", json=record)
    assert response.status_code == 200
    result = response.json()
    assert set(result) == {"risk_probability", "decision", "threshold", "disclaimer"}
    assert 0 <= result["risk_probability"] <= 1
    assert result["decision"] == ("flag" if result["risk_probability"] >= result["threshold"] else "no_flag")
    assert result["disclaimer"] == DISCLAIMER
    health = client.get("/health")
    assert health.status_code == 200
    assert health.json() == {"model_loaded": True, "threshold": result["threshold"]}


@pytest.mark.parametrize("updates", [
    {"AGE": 5}, {"SEX": 3}, {"AGE": "25"}, {"AGE": 25.0}, {"AGE": True},
    {"ID": 1}, {"LIMIT_BAL": 0}, {"EDUCATION": 7}, {"MARRIAGE": 4},
    {"PAY_0": -3}, {"PAY_6": 9}, {"PAY_AMT1": -1},
])
def test_invalid_record(client: TestClient, record: dict[str, int], updates: dict[str, object]) -> None:
    assert client.post("/predict", json={**record, **updates}).status_code == 422


def test_missing_field(client: TestClient, record: dict[str, int]) -> None:
    del record["AGE"]
    assert client.post("/predict", json=record).status_code == 422


def test_education_recode_preserves_prediction(client: TestClient, record: dict[str, int]) -> None:
    raw = client.post("/predict", json={**record, "EDUCATION": 5})
    clean = client.post("/predict", json={**record, "EDUCATION": 4})
    assert raw.status_code == clean.status_code == 200
    assert raw.json() == clean.json()


def test_prediction_from_artifacts_only(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, record: dict[str, int],
) -> None:
    for filename in ("model.joblib", "threshold.json"):
        copy2(ARTIFACT_DIR / filename, tmp_path / filename)
    monkeypatch.chdir(tmp_path)
    assert {path.name for path in tmp_path.iterdir()} == {"model.joblib", "threshold.json"}
    with TestClient(create_app(tmp_path)) as active:
        assert active.post("/predict", json=record).status_code == 200


def test_missing_artifacts(tmp_path: Path, record: dict[str, int]) -> None:
    with TestClient(create_app(tmp_path)) as active:
        assert active.get("/health").json() == {"model_loaded": False, "threshold": None}
        assert active.post("/predict", json=record).status_code == 503
