import pandas as pd
import pytest

from src.data.ingestion import COLUMNS, TARGET, read_workbook
from src.data.preprocessing import FEATURES, prepare_dataset


def test_features_are_ordered_and_labels_are_separate(sample_data: pd.DataFrame) -> None:
    features, labels = prepare_dataset(sample_data[sample_data.columns[::-1]])
    assert tuple(features.columns) == FEATURES
    assert labels.tolist() == sample_data[TARGET].tolist()


def test_nonfinite_features_are_rejected(sample_data: pd.DataFrame) -> None:
    invalid = sample_data.assign(LIMIT_BAL=float("nan"))
    with pytest.raises(ValueError, match="finite"):
        prepare_dataset(invalid)


def test_invalid_workbook_headers_are_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    from pathlib import Path

    monkeypatch.setattr(pd, "read_excel", lambda *args, **kwargs: pd.DataFrame(columns=COLUMNS[:-1]))
    with pytest.raises(ValueError, match="Unexpected workbook columns"):
        read_workbook(Path("sample.xls"))
