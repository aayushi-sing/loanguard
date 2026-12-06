import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlretrieve

import pandas as pd

URL = "https://archive.ics.uci.edu/static/public/350/default+of+credit+card+clients.zip"
WORKBOOK = "default of credit card clients.xls"
RAW_PATH = Path("data/raw") / WORKBOOK
TARGET = "default payment next month"
PAY_STATUS = ("PAY_0", "PAY_2", "PAY_3", "PAY_4", "PAY_5", "PAY_6")
BILLS = tuple(f"BILL_AMT{i}" for i in range(1, 7))
PAYMENTS = tuple(f"PAY_AMT{i}" for i in range(1, 7))
COLUMNS = ("ID", "LIMIT_BAL", "SEX", "EDUCATION", "MARRIAGE", "AGE",
           *PAY_STATUS, *BILLS, *PAYMENTS, TARGET)


def read_workbook(path: Path) -> pd.DataFrame:
    # Row 1 contains UCI's X1–X23 labels. Row 2 contains the descriptive headers.
    frame = pd.read_excel(path, header=1, engine="xlrd")
    if tuple(frame.columns) != COLUMNS:
        raise ValueError(f"Unexpected workbook columns: {frame.columns.tolist()}")
    return frame


def download_workbook(path: Path) -> pd.DataFrame:
    from zipfile import ZipFile

    path.parent.mkdir(parents=True, exist_ok=True)
    # Validate the workbook before replacing any existing download.
    with TemporaryDirectory(dir=path.parent) as temporary:
        archive = Path(temporary) / "uci.zip"
        urlretrieve(URL, archive)
        candidate = Path(temporary) / WORKBOOK
        with ZipFile(archive) as bundle:
            candidate.write_bytes(bundle.read(WORKBOOK))
        frame = read_workbook(candidate)
        candidate.replace(path)
    return frame


def main() -> None:
    parser = argparse.ArgumentParser(description="Download and verify the UCI workbook.")
    parser.add_argument("--output", type=Path, default=RAW_PATH)
    args = parser.parse_args()
    frame = download_workbook(args.output)
    print(f"{len(frame):,} rows. Columns: {', '.join(frame.columns)}")


if __name__ == "__main__":
    main()
