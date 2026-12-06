import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from src.data.ingestion import BILLS, COLUMNS, PAYMENTS, PAY_STATUS, RAW_PATH, TARGET, read_workbook

# Keep the baseline input contract while retaining demographics in the processed table.
FEATURES = ("LIMIT_BAL", *PAY_STATUS, *BILLS, *PAYMENTS)
PROCESSED_COLUMNS = tuple(column for column in COLUMNS if column != "ID")
PROCESSED_PATH = Path("data/processed/credit_cards.csv")
PROFILE_PATH = Path("reports/data_profile.json")


def feature_frame(frame: pd.DataFrame) -> pd.DataFrame:
    ordered = frame.loc[:, list(FEATURES)].apply(pd.to_numeric, errors="raise")
    if not np.isfinite(ordered.to_numpy(dtype=float)).all():
        raise ValueError("Features must contain finite values.")
    return ordered


def prepare_dataset(frame: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    labels = frame[TARGET]
    if not labels.isin([0, 1]).all():
        raise ValueError("Default labels must be 0 or 1.")
    return feature_frame(frame), labels.astype(int)


def clean_education(values: pd.Series) -> pd.Series:
    # The source documents 4 as "other" but does not define 0, 5, or 6.
    return values.replace({0: 4, 5: 4, 6: 4})


def clean_marriage(values: pd.Series) -> pd.Series:
    # Keep undocumented records by using the source's "other" category.
    return values.replace({0: 3})


def clean_demographics(frame: pd.DataFrame) -> pd.DataFrame:
    return frame.assign(
        EDUCATION=clean_education(frame["EDUCATION"]),
        MARRIAGE=clean_marriage(frame["MARRIAGE"]),
    )


def clean_dataset(frame: pd.DataFrame) -> pd.DataFrame:
    features, labels = prepare_dataset(frame)
    # Keep the observed repayment codes, including -2, -1, and 0, as numeric values.
    columns = ["SEX", "EDUCATION", "MARRIAGE", "AGE"]
    cleaned = features.assign(**{column: frame[column] for column in columns}, **{TARGET: labels})
    return clean_demographics(cleaned).loc[:, list(PROCESSED_COLUMNS)]


def profile_dataset(frame: pd.DataFrame) -> dict[str, object]:
    label_counts = frame[TARGET].value_counts(dropna=False).sort_index()
    return {
        "row_count": len(frame),
        "column_count": len(frame.columns),
        "columns": frame.columns.tolist(),
        "dtypes": {column: str(dtype) for column, dtype in frame.dtypes.items()},
        "missing_values": {column: int(count) for column, count in frame.isna().sum().items()},
        "duplicate_rows": int(frame.duplicated().sum()),
        "class_balance": {
            str(label): {"count": int(count), "fraction": float(count / len(frame))}
            for label, count in label_counts.items()
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Clean and profile the UCI credit card data.")
    parser.add_argument("--input", type=Path, default=RAW_PATH)
    parser.add_argument("--output", type=Path, default=PROCESSED_PATH)
    parser.add_argument("--profile", type=Path, default=PROFILE_PATH)
    args = parser.parse_args()
    raw = read_workbook(args.input)
    cleaned = clean_dataset(raw)
    profile = json.dumps({"raw": profile_dataset(raw), "processed": profile_dataset(cleaned)}, indent=2)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.profile.parent.mkdir(parents=True, exist_ok=True)
    cleaned.to_csv(args.output, index=False)
    args.profile.write_text(profile + "\n", encoding="utf-8")
    print(profile)


if __name__ == "__main__":
    main()
