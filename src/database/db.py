import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd

from src.data.preprocessing import prepare_dataset


def import_dataset(path: Path, frame: pd.DataFrame) -> int:
    """Replace the SQLite dataset table with validated modeling data."""
    features, labels = prepare_dataset(frame)
    with closing(sqlite3.connect(path)) as connection:
        return features.join(labels).to_sql(
            "credit_cards", connection, if_exists="replace", index=False
        )
