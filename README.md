# LoanGuard

LoanGuard is a portfolio project that predicts next-month credit card default from
historical account data. It uses UCI's **Default of Credit Card Clients** dataset:
30,000 credit card client records from Taiwan with repayment history from April
through September 2005. This is **credit card default data, not auto loan data**.
The model is a demonstration and should not be used for lending decisions.

Dataset credit: I-Cheng Yeh (2009), UCI Machine Learning Repository,
[Default of Credit Card Clients](https://doi.org/10.24432/C55S3H), CC BY 4.0.

## Setup and run

From the repository root in Windows PowerShell with Python 3.11 installed:

```powershell
py -3.11 -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
.venv/Scripts/python.exe -m src.data.ingestion
.venv/Scripts/python.exe -m src.data.preprocessing
.venv/Scripts/python.exe -m src.models.train
.venv/Scripts/python.exe -m pytest
.venv/Scripts/python.exe -m uvicorn api.main:app
```

If Python 3.11 is managed by uv, use `uv venv --python 3.11 --seed .venv`
for the first command. On Linux or macOS use `python3.11 -m venv .venv`
and replace `.venv/Scripts/python.exe` with `.venv/bin/python`.

Ingestion verifies the original workbook headers, including `PAY_0` followed
by `PAY_2` through `PAY_6` and the target `default payment next month`.
The baseline uses the credit limit and 18 account-history fields. It excludes
the client ID, sex, education, marital status, and age. Training fits a scaled
logistic regression on a stratified 80/20 split and writes held-out metrics
to `reports/metrics.json`.

## API

Open `http://127.0.0.1:8000/docs` for the schema and interactive requests.
Send the 19 integer features to `POST /predict` to receive a model score and
a binary prediction at a threshold of 0.5. `GET /health` reports whether
the server loaded the model. Prediction returns HTTP 503 when the artifact
is missing.

For deployment, run from the project root with `artifacts/model.joblib`
present, or set `LOANGUARD_MODEL_PATH` to its location. Use the pinned
dependencies and load artifacts you trust. The model artifact can be committed
to Git. The downloaded workbook and processed CSV are ignored.

## SQL

Run `.venv/Scripts/python.exe -m src.database.db` after preprocessing to load
the cleaned table and save six aggregate profiles to `reports/sql_profile.csv`.
Preprocessing also saves raw and cleaned summaries to `reports/data_profile.json`.
The processed table retains demographics for a later comparison.

`src.database.db.import_dataset` loads a pandas DataFrame into a SQLite
`credit_cards` table. Pass the processed CSV as a DataFrame, then run
`sql/default_rate.sql` against the resulting database to summarize the labels.

CI runs the tests on Python 3.11 using synthetic test data.

## Learning documentation

Start with [Project context](docs/PROJECT_CONTEXT.md) for the file map, decisions,
learning log, glossary, and interview practice. Before the final commit of each
phase, follow the documentation routine in that guide.

To create an AI chat bundle, run `.venv/Scripts/python.exe scripts/export_context.py`.
The generated `context_export.txt` is ignored by Git.
