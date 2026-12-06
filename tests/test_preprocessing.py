import pandas as pd
import pytest

from src.data.ingestion import COLUMNS, PAY_STATUS, TARGET, read_workbook
from src.data.preprocessing import (
    FEATURES, clean_dataset, clean_education, clean_marriage, prepare_dataset, profile_dataset,
)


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


def test_education_recodes_only_undocumented_values() -> None:
    original = pd.Series([0, 1, 2, 3, 4, 5, 6])
    expected = pd.Series([4, 1, 2, 3, 4, 4, 4])
    pd.testing.assert_series_equal(clean_education(original), expected)
    assert original.tolist() == [0, 1, 2, 3, 4, 5, 6]


def test_marriage_recodes_only_undocumented_zero() -> None:
    original = pd.Series([0, 1, 2, 3])
    expected = pd.Series([3, 1, 2, 3])
    pd.testing.assert_series_equal(clean_marriage(original), expected)
    assert original.tolist() == [0, 1, 2, 3]


def test_cleaning_preserves_all_repayment_codes(sample_data: pd.DataFrame) -> None:
    raw = sample_data.iloc[:4].assign(SEX=1, EDUCATION=2, MARRIAGE=1, AGE=30)
    for column in PAY_STATUS:
        raw[column] = [-2, -1, 0, 2]
    cleaned = clean_dataset(raw)
    pd.testing.assert_frame_equal(cleaned[list(PAY_STATUS)], raw[list(PAY_STATUS)])


def test_cleaning_keeps_demographics_and_original_names_and_drops_only_id(
    sample_data: pd.DataFrame,
) -> None:
    raw = sample_data.assign(SEX=2, EDUCATION=0, MARRIAGE=0, AGE=35)
    cleaned = clean_dataset(raw)
    assert set(cleaned.columns) == set(raw.columns) - {"ID"}
    assert "PAY_0" in cleaned and TARGET in cleaned
    assert len(cleaned) == len(raw)
    assert cleaned["SEX"].eq(2).all() and cleaned["AGE"].eq(35).all()
    assert cleaned["EDUCATION"].eq(4).all() and cleaned["MARRIAGE"].eq(3).all()
    pd.testing.assert_series_equal(cleaned[TARGET], raw[TARGET])


def test_cleaning_keeps_distinct_clients_with_identical_fields(
    sample_data: pd.DataFrame,
) -> None:
    raw = sample_data.iloc[[0, 0]].reset_index(drop=True)
    raw = raw.assign(ID=[1, 2], SEX=1, EDUCATION=2, MARRIAGE=1, AGE=30)
    cleaned = clean_dataset(raw)
    assert len(cleaned) == 2
    assert cleaned.duplicated().sum() == 1


def test_profile_measures_schema_missing_values_duplicates_and_balance() -> None:
    frame = pd.DataFrame({"AGE": [30.0, 30.0, None], TARGET: [0, 0, 1]})
    profile = profile_dataset(frame)
    assert profile["columns"] == ["AGE", TARGET]
    assert profile["row_count"] == 3
    assert profile["column_count"] == 2
    assert profile["dtypes"] == {"AGE": "float64", TARGET: "int64"}
    assert profile["missing_values"] == {"AGE": 1, TARGET: 0}
    assert profile["duplicate_rows"] == 1
    assert profile["class_balance"] == {
        "0": {"count": 2, "fraction": 2 / 3},
        "1": {"count": 1, "fraction": 1 / 3},
    }
