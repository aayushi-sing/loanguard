# Learning log

## Phase 1 — Scaffold and environment

**What was built**

A Python package layout, a virtual environment, and a Git repository.

- `README.md` gives an overview and run commands. `requirements.txt` tells pip which package versions to install.
- `.gitignore` keeps local dependencies, generated data, and the context export out of Git.
- `src/__init__.py`, `src/data/__init__.py`, `src/models/__init__.py`, `src/database/__init__.py`, and `api/__init__.py` mark importable packages. They contain no functions.
- The `.gitkeep` files in `data/raw`, `data/processed`, `notebooks`, `sql`, `docs`, `artifacts`, and `reports` let Git track the folder layout even before those folders contain other files.

**Key concept**

A virtual environment keeps project dependencies together. For example, running `.venv/Scripts/python.exe -m pytest` uses this project's installed pytest.

### My own notes

## Phase 2 — Dataset and feature preparation

**What was built**

A repeatable download and a checked modeling table.

- `src/data/ingestion.py` defines the download location and expected headers. `read_workbook` reads the second row as headers and checks their exact order. `download_workbook` fetches the ZIP, extracts the expected workbook into a temporary folder, and validates it before replacing the local copy. `main` accepts an output path and prints the row count and headers.
- `src/data/preprocessing.py` defines the model's feature order. `feature_frame` selects the fields, converts them to numbers, and rejects missing or infinite values. `prepare_dataset` also checks the 0/1 label and returns features and labels separately. `main` reads the workbook and writes the processed CSV.
- `data/raw/default of credit card clients.xls` is the original workbook. `data/processed/credit_cards.csv` is the derived table used for training.

**Key concept**

The feature is what you know before prediction and the label is the answer. For example, `PAY_0` is a past repayment status and the next-month default column is the answer to predict.

### My own notes

## Phase 3 — Baseline model and metrics

**What was built**

A fitted classifier, held-out metrics, and reusable scoring code.

- `src/models/train.py` has `fit_model`, which fits a scaler and logistic regression as one pipeline. `train_and_evaluate` prepares the data, makes the stratified 80/20 split, and computes scores on held-out rows. `main` reads the processed CSV and saves the pipeline and report.
- `src/models/evaluate.py` has `classification_metrics`, which calculates ROC AUC, average precision, and balanced accuracy. Balanced accuracy uses the 0.5 cutoff.
- `src/models/predict.py` has `load_model`, which opens the saved pipeline, and `predict_default`, which orders one account's features, asks the pipeline for its default score, and applies the 0.5 cutoff.
- `artifacts/model.joblib` contains the fitted pipeline. The historical held-out baseline report was archived in Phase 2.

**Key concept**

The scaler learns from examples. If it learned the average bill balance from the holdout too, the training process would gain information from held-out rows.

### My own notes

## Phase 4 — SQL and API integration

**What was built**

A local SQL summary and a web service for scoring one account.

- `src/database/db.py` has `import_dataset`, which validates the data and replaces the SQLite `credit_cards` table with the modeling columns. `data/processed/credit_cards.sqlite` is a local example database.
- `sql/default_rate.sql` counts rows, sums the 1/0 labels, and averages them to get the default rate.
- `api/schemas.py` defines `CreditCardRecord`, which checks that requests contain the expected integer fields, and `Prediction`, which describes the binary prediction and score.
- `api/main.py` has `create_app`, which builds a FastAPI app for a chosen model path. Its `lifespan` loads the model when the app starts. `health` reports whether the model is loaded. `predict` validates and scores the request through the schema and model, returning HTTP 503 if the model is missing and HTTP 422 for invalid inputs. The module-level `app` is the instance that Uvicorn serves.

**Key concept**

An API contract defines what callers must send and what comes back. A valid record goes to `POST /predict`; omitting `LIMIT_BAL` gives a validation error.

### My own notes

## Phase 5 — Tests and CI

**What was built**

Local tests and a workflow that runs them for pushes and pull requests.

- `tests/conftest.py` defines `sample_data`, a shared fixture that creates a small synthetic table with both labels.
- In `tests/test_preprocessing.py`, `test_features_are_ordered_and_labels_are_separate` checks column order and labels, `test_nonfinite_features_are_rejected` checks rejection of invalid numbers, and `test_invalid_workbook_headers_are_rejected` simulates an unexpected header.
- In `tests/test_model.py`, `test_model_round_trip` trains, saves, and reloads a model, then compares predictions and checks the reported metrics.
- In `tests/test_api.py`, `test_prediction_and_validation` checks a good prediction and malformed requests, and `test_missing_model_returns_503` checks what happens when the artifact is absent.
- `.github/workflows/tests.yml` installs packages with Python 3.11 and runs pytest.

**Key concept**

A fixture gives tests a repeatable starting point. The 20 synthetic rows allow the model and API tests to run without the UCI download.

### My own notes

## Phase 6 — Documentation and export

**What was built**

Beginner notes that can be read in the repository or shared in a single text file.

- `docs/PROJECT_CONTEXT.md` describes the goal, dataset, files, commands, and phase status.
- `docs/DECISIONS.md` pairs decisions with reasons and alternatives.
- `docs/LEARNING_LOG.md` explains what changed across phases.
- `docs/GLOSSARY.md` gives plain-English definitions with project examples.
- `docs/INTERVIEW_NOTES.md` leaves room for personal interview answers.
- `scripts/export_context.py` has `project_files`, which finds the selected project text files, `render_tree`, which formats their paths as a tree, `build_export`, which combines the tree and file contents, and `main`, which writes `context_export.txt` at the project root.

**Key concept**

A context bundle gives an assistant both the code and its intent. For example, it can read the fixed cutoff in the current code alongside the planned validation-based rule.

### My own notes

## Phase 1 follow-up — Data profiling, SQL, and cleaning

**What was built**

The processed table retains demographics. The data profile documents what was in the workbook, and the SQL report summarizes groups without exporting any individual rows.

- `src/data/preprocessing.py` adds `clean_education` and `clean_marriage` to replace undocumented codes with other without modifying the original series. `clean_dataset` assembles the validated data with demographics, original headers, and no ID. `profile_dataset` counts rows, missing values, repeated rows, and each label and records the column names and types. `main` writes the cleaned CSV and prints and saves both profiles.
- `src/database/db.py` updates `import_dataset` to load the cleaned table. `run_profiles` reads the named SQL queries and stacks their aggregate results. `main` runs the import, executes the queries, and saves the report.
- `sql/profiling.sql` defines six queries. Five summarize default rates overall and by education, marriage, age band, or most recent repayment status. The sixth compares average bill and payment amounts by default outcome.
- `reports/data_profile.json` records the measured raw and processed schema and counts. `reports/sql_profile.csv` stores the aggregate query results. The previous metrics report received a superseded note. This phase produced no new model scores.
- `docs/cleaning_decisions.md` lists the observed codes, affected rows, and reasons for each rule.
- In `tests/test_preprocessing.py`, `test_education_recodes_only_undocumented_values` and `test_marriage_recodes_only_undocumented_zero` check the mappings and verify the inputs were left intact. `test_cleaning_preserves_all_repayment_codes` checks that the status columns survive unchanged. `test_cleaning_keeps_demographics_and_original_names_and_drops_only_id` checks the output columns and applied recodes. `test_cleaning_keeps_distinct_clients_with_identical_fields` checks that equal non-ID rows survive. `test_profile_measures_schema_missing_values_duplicates_and_balance` checks all profile fields using a small table with a repeated row and a missing value.

**Key concept**

An aggregate groups many rows into a summary. For example, averaging the 0/1 label gives 0.2212, meaning 22.12% of the clients in this workbook defaulted.

### My own notes

## Phase 2 — Modeling, threshold selection, and evaluation

**What was built**

Five pipelines are compared on validation rows. The winner and its validation-selected threshold are frozen before a single final test pass.

- `src/models/train.py` defines `SplitIndices` to name the partitions. `split_indices` makes two stratified splits and returns zero-based row positions. `build_pipeline` chooses the classifier and defines which fields are scaled or one-hot encoded. `train_and_evaluate` supports the existing synthetic API test using its earlier field set and validation rows only. `write_json` formats reports. `feature_importance_table` extracts the two logistic models' coefficients and shuffles inputs on validation to assess the better boosting model. `main` builds candidates, writes the validation and ablation reports, saves the winner and threshold, and records its single test run.
- In `src/models/evaluate.py`, `classification_metrics` scores both the ranking and the binary predictions. `minimum_cost_threshold` sorts candidate cutoffs, counts the two types of error, and picks the cheapest cutoff.
- `tests/test_model.py` checks that a fitted pipeline survives saving and loading and returns valid probabilities, that the split is repeatable and disjoint, that threshold selection finds the cheapest toy cutoff, and that the dummy predicts only the majority class.
- `artifacts/split_indices.json` records row membership. `artifacts/model.joblib` and `artifacts/threshold.json` save the model and decision rule. The validation JSON, sensitivity CSV, ablation JSON, and importance CSV describe development results. The test JSON, confusion matrix image, and audit log record the final check.

**Key concept**

Thresholds trade one kind of mistake for another. If missed defaults cost five units and false alerts cost one, two missed defaults and eight false alerts cost 18 units. Three missed defaults and one false alert cost 16 units. The ratio is an assumption for this exercise.

### My own notes

## Phase 3 prediction API, tests, and CI

**What was built**

The service accepts 23 raw input fields and uses the Phase 2 model and threshold. Both artifacts are loaded once per app startup. No raw workbook or processed table is needed to serve predictions.

**Request lifecycle**

1. A client sends a JSON object to `POST /predict`.
2. Pydantic checks every required field, integer type, and allowed range and rejects extra fields. An invalid request returns HTTP 422.
3. The shared cleanup maps undocumented education and marriage values to their documented other categories. The model input builder prepares a one-row table in the fitted model's exact column order with the same integer dtype as training. In code, the ordered table is assembled first and the cleanup preserves its layout.
4. The saved scikit-learn pipeline applies its fitted transformations and computes the score for class 1, next-month default.
5. The score is compared with the saved threshold. At or above it gives `flag`; below it gives `no_flag`.
6. The API returns the score, decision, threshold, and portfolio disclaimer as JSON.

**Files and functions**

- `src/data/preprocessing.py` adds `clean_demographics`, which calls the existing education and marriage rules for both the training table and prediction input.
- In `src/models/predict.py`, `load_model` opens the trusted model file, `load_model_artifacts` loads the pair and checks compatibility, `inference_frame` builds and cleans the ordered integer table, and `predict_one` scores it and applies the saved decision rule. `PredictionResult` names the three values returned by the prediction function.
- In `api/schemas.py`, `CreditCardRecord` specifies the 23 fields and their constraints. `Prediction` describes the four response fields.
- In `api/main.py`, `create_app` configures `lifespan`, which loads and stores the pair. `health` reports readiness and threshold. `predict` calls the pure prediction entry point with app-scoped artifacts.
- `tests/test_api.py` checks valid and invalid JSON, health, category recoding, and service behavior with only the two artifact files present. `tests/test_model.py` checks training and inference frame parity, fitted categories, and an inclusive threshold using a tiny pipeline.
- `.github/workflows/tests.yml` installs pinned dependencies on Python 3.11 and runs pytest on pushes and pull requests.

**Key concept**

Validation and cleaning have different jobs. The API accepts integer education code 5, and cleaning changes it to 4 before the encoder sees it. The string "5" fails validation.

### My own notes

## Phase 4 deployment preparation and README

**What was built**

The API can be packaged as a container with both saved artifacts. The repository includes a hosting configuration, two example requests, and a portfolio README.

- `Dockerfile` uses Python 3.11 slim, installs the pinned requirements, copies the API and source plus the trained model and threshold, and starts Uvicorn as a non-root user. `PORT` controls the listening port and defaults to 8000.
- `.dockerignore` keeps local files such as datasets, virtual environments, and Git history outside the build context.
- `render.yaml` defines a free Docker web service and tells Render to health-check `/health`.
- `examples/flag.json` and `examples/no_flag.json` are synthetic accounts with opposite decisions. `examples/README.md` shows the curl commands.
- `README.md` explains the problem and workflow, reproduces the saved evaluation results, and documents usage and limitations.

**Key concept**

A container packages the files needed to run a service. For example, the API builds its input table from request JSON and uses the model and threshold stored in the image, so it can serve without the UCI workbook or processed CSV.

### My own notes
