import argparse
import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd

from src.data.preprocessing import PROCESSED_PATH, clean_dataset

DATABASE_PATH = PROCESSED_PATH.with_suffix(".sqlite")
QUERIES_PATH = Path("sql/profiling.sql")
REPORT_PATH = Path("reports/sql_profile.csv")


def import_dataset(path: Path, frame: pd.DataFrame) -> int:
    """Replace the SQLite dataset table with cleaned credit card records."""
    cleaned = clean_dataset(frame)
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path)) as connection:
        return cleaned.to_sql("credit_cards", connection, if_exists="replace", index=False)


def run_profiles(path: Path, queries_path: Path) -> pd.DataFrame:
    results: list[pd.DataFrame] = []
    # Each checked-in query starts with a comment naming its result group.
    statements = queries_path.read_text(encoding="utf-8").strip().rstrip(";").split(";")
    with closing(sqlite3.connect(path)) as connection:
        for statement in statements:
            header, query = statement.strip().split("\n", maxsplit=1)
            result = pd.read_sql_query(query, connection)
            result.insert(0, "profile", header.removeprefix("-- "))
            results.append(result)
    return pd.concat(results, ignore_index=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Import cleaned data and run SQL profiles.")
    parser.add_argument("--input", type=Path, default=PROCESSED_PATH)
    parser.add_argument("--database", type=Path, default=DATABASE_PATH)
    parser.add_argument("--queries", type=Path, default=QUERIES_PATH)
    parser.add_argument("--report", type=Path, default=REPORT_PATH)
    args = parser.parse_args()

    row_count = import_dataset(args.database, pd.read_csv(args.input))
    results = run_profiles(args.database, args.queries)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    results.to_csv(args.report, index=False)
    print(f"Imported {row_count:,} rows. Saved {len(results)} aggregate rows to {args.report}.")


if __name__ == "__main__":
    main()
