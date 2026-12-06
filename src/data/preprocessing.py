import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from src.data.ingestion import BILLS, PAYMENTS, PAY_STATUS, RAW_PATH, TARGET, read_workbook

# Use account history and credit limit as the baseline model inputs.
FEATURES = ("LIMIT_BAL", *PAY_STATUS, *BILLS, *PAYMENTS)
PROCESSED_PATH = Path("data/processed/credit_cards.csv")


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


def main() -> None:
    parser = argparse.ArgumentParser(description="Prepare model features and labels.")
    parser.add_argument("--input", type=Path, default=RAW_PATH)
    parser.add_argument("--output", type=Path, default=PROCESSED_PATH)
    args = parser.parse_args()
    features, labels = prepare_dataset(read_workbook(args.input))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    features.assign(**{TARGET: labels}).to_csv(args.output, index=False)


if __name__ == "__main__":
    main()
