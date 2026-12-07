# LoanGuard project context

LoanGuard predicts whether a credit card client will default the following month. I'm building it as a portfolio project for an AI/IT Engineer role to show how I can take a dataset through validation, modeling, SQL analysis, API integration, testing, and Git version control.

## Dataset

UCI's Default of Credit Card Clients workbook contains 30,000 client records from Taiwan with account history from April through September 2005. The target, `default payment next month`, uses 1 for default and 0 for no default. This is credit card default data. It contains no auto loans and cannot establish how well the model would work for auto loans, today's customers, or other populations. The month fields describe history within each record, and the workbook has no usable per-row prediction date for a chronological split. [UCI dataset and attribution](https://doi.org/10.24432/C55S3H)

## Tech stack

Python 3.11 runs the project. pandas handles tables, NumPy checks numeric values, and xlrd reads the original Excel workbook. scikit-learn fits and evaluates the model, and joblib saves it. SQLite and SQL summarize the dataset. FastAPI, Pydantic, and Uvicorn serve and validate requests. pytest and HTTPX test the code and API. Git tracks changes and GitHub Actions runs the tests. Matplotlib is installed for future charts.

## Folder structure

| File | Purpose |
| --- | --- |
| README.md | Public project summary and setup instructions. |
| requirements.txt | Pins the Python package versions. |
| Dockerfile | Builds the non-root Python 3.11 API image. |
| .dockerignore | Limits the Docker build context to the service files. |
| render.yaml | Defines a free Render Docker web service and its health check. |
| examples/flag.json | Synthetic request that returns flag. |
| examples/no_flag.json | Synthetic request that returns no_flag. |
| examples/README.md | Shows how to send both samples with curl. |
| .gitignore | Ignores local environments, data, caches, and the context export. |
| .github/workflows/tests.yml | Runs the test suite on Python 3.11. |
| src/__init__.py | Marks the main source package. |
| src/data/__init__.py | Marks the data package. |
| src/data/ingestion.py | Downloads the UCI workbook and verifies its exact headers. |
| src/data/preprocessing.py | Cleans and profiles the workbook while preserving demographics for comparison. |
| src/models/__init__.py | Marks the model package. |
| src/models/train.py | Splits the data, trains and compares pipelines, and evaluates the frozen winner. |
| src/models/evaluate.py | Calculates classification metrics and searches for the cheapest validation cutoff. |
| src/models/predict.py | Loads the trained pipeline and threshold, prepares one record, and applies the decision rule. |
| src/database/__init__.py | Marks the database package. |
| src/database/db.py | Imports cleaned records into SQLite and runs the profiling queries. |
| sql/.gitkeep | Preserves the SQL folder in Git. |
| sql/profiling.sql | Runs six aggregate profiles over the cleaned table. |
| sql/default_rate.sql | Counts accounts and defaults and calculates the overall default rate. |
| api/__init__.py | Marks the API package. |
| api/main.py | Serves the frontend, API, and health route. |
| frontend/index.html | Defines the browser form, result, and model summary. |
| frontend/styles.css | Styles the responsive form in light and dark mode. |
| frontend/app.js | Loads presets, sends predictions, and renders results and metrics. |
| frontend/stats.json | Generated public metrics from the saved evaluation reports. |
| scripts/build_frontend_stats.py | Copies the metrics needed by the browser from the reports. |
| tests/test_frontend.py | Checks page routes, report parity, and preset parity. |
| api/schemas.py | Defines accepted requests and prediction responses. |
| tests/conftest.py | Shares a small synthetic dataset across tests. |
| tests/test_preprocessing.py | Checks feature order, invalid values, and workbook headers. |
| tests/test_model.py | Checks a trained model before and after saving and loading it. |
| tests/test_api.py | Checks predictions, invalid requests, and missing artifacts. |
| data/raw/.gitkeep | Preserves the raw data folder in Git. |
| data/raw/default of credit card clients.xls | Local workbook created by ingestion. |
| data/processed/.gitkeep | Preserves the processed data folder in Git. |
| data/processed/credit_cards.csv | Local modeling table created by preprocessing. |
| data/processed/credit_cards.sqlite | Local database created during the SQL smoke test. |
| artifacts/.gitkeep | Preserves the model artifact folder in Git. |
| artifacts/model.joblib | Committed Phase 2 pipeline used by the API, with 23 expected inputs. |
| reports/.gitkeep | Preserves the reports folder in Git. |
| reports/data_profile.json | Records the measured raw and cleaned schemas and counts. |
| reports/sql_profile.csv | Stores six sets of SQL aggregate results. |
| artifacts/split_indices.json | Zero-based processed CSV row positions for the three splits. |
| artifacts/threshold.json | The frozen model name, threshold, and expected input columns. |
| reports/validation_results.json | Metrics for the five candidates at a shared 0.5 cutoff. |
| reports/threshold_sensitivity.csv | Cheapest validation thresholds under three cost assumptions. |
| reports/ablation.json | Validation comparison of the winner with and without all four demographics. |
| reports/feature_importance.csv | Logistic coefficients and validation permutation importance. |
| reports/test_results.json | Metrics for the frozen model and threshold on the test set. |
| reports/confusion_matrix.png | A labeled image of the final test confusion matrix. |
| reports/test_evaluation.log | Records the single final test run and guards against accidental reruns. |
| notebooks/.gitkeep | Reserves a folder for exploratory notebooks. |
| docs/.gitkeep | Preserves the documentation folder in Git. |
| docs/PROJECT_CONTEXT.md | Explains the project and tracks completed work. |
| docs/cleaning_decisions.md | Records raw codes, affected rows, and cleaning reasons. |
| docs/DECISIONS.md | Records design choices, reasons, and alternatives. |
| docs/LEARNING_LOG.md | Personal study notes for each phase, kept locally and unpublished in this repository. |
| docs/GLOSSARY.md | Defines project vocabulary with examples. |
| docs/INTERVIEW_NOTES.md | Personal interview study notes, kept locally and unpublished in this repository. |
| scripts/export_context.py | Builds a single text bundle for an AI assistant. |
| context_export.txt | Local text bundle generated by the exporter. |

## Run locally

From the repository root in PowerShell, with Python 3.11 installed:

```powershell
py -3.11 -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
.venv/Scripts/python.exe -m src.data.ingestion
.venv/Scripts/python.exe -m src.data.preprocessing
.venv/Scripts/python.exe -m src.database.db
.venv/Scripts/python.exe -m src.models.train
.venv/Scripts/python.exe -m pytest
```

If you already have `.venv`, reuse the existing processed data and read the committed Phase 2 reports. The training command guards the recorded test run against reruns in the same report directory. The API uses the committed Phase 2 pipeline and saved threshold. From the repository root, run `.venv/Scripts/python.exe -m uvicorn api.main:app` and open `http://127.0.0.1:8000/` for the form or `http://127.0.0.1:8000/docs` for the API docs. With the default artifact location, the API and tests work without a data download. Set `LOANGUARD_ARTIFACT_DIR` to use a different directory containing both files. To refresh and share the learning material, run `.venv/Scripts/python.exe scripts/export_context.py` and upload the generated `context_export.txt`. You can ask the assistant to explain one phase at a time, quiz you, and point to relevant files.

## Current status

- [x] Project scaffold and Python 3.11 dependency setup.
- [x] Verified UCI ingestion and preprocessing.
- [x] Phase 1 data profiling, demographic cleaning, and six aggregate SQL profiles. The data contains 6,636 defaults (22.12%) and no missing cells. The processed CSV keeps all demographics and excludes only ID.
- [x] Earlier 80/20 baseline archived. Phase 2 replaced its evaluation workflow.
- [x] SQLite import, default-rate query, and local FastAPI service.
- [x] Phase 3 API, 32 automated tests, and Python 3.11 CI with a pip cache keyed by requirements.txt.
- [x] Learning documentation and context exporter.
- [x] Phase 2 modeling and evaluation with stratified 70/15/15, validation-only model and threshold selection, demographic ablation, and a single final test pass. The test set has 2,976 rows in common with the historical holdout, so it is not an independent external dataset. Phase 2 reserved its test rows from its own fitting and selection.
- [x] Phase 4 deployment preparation, Render Blueprint, verified example requests, and portfolio README. The Docker image ran as a non-root user with no data folders, and both default and configured ports passed local checks.
- [x] Phase 5 same-origin frontend, generated report summary, and Docker packaging.
- [ ] Fairness evaluation.

## End-of-phase documentation routine

Before the final commit of every phase, update this status, add decisions and alternatives to `DECISIONS.md`, explain the work in `LEARNING_LOG.md`, and add or revise terms in `GLOSSARY.md`. Keep personal notes and interview answers locally.
