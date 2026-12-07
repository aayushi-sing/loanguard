# LoanGuard

## 1. User problem

Loan officers assessing the chance of missed payments have to review a mix of
repayment statuses, bills, and recent payments. LoanGuard is a portfolio demo
that explores this problem using historical credit card default data.

## 2. Workflow change

A reviewer sends one account's history to an API. The API validates the inputs,
returns a model-estimated probability of next-month default, and labels the
result `flag` or `no_flag` using a saved cutoff.

## 3. Benefit

The demo shows how a consistent scoring rule can help prioritize manual review
and make the tradeoff between missed defaults and false alerts visible.

## 4. What I built and tested

I built LoanGuard for an AI/IT Engineer portfolio using Python 3.11, pandas,
NumPy, SQLite and SQL, scikit-learn, FastAPI, Pydantic, Uvicorn, pytest, and
GitHub Actions. Docker and a Render Blueprint package the API for hosting.

The workflow downloads and checks the UCI workbook, cleans undocumented category
codes, and profiles the dataset with SQL. It then creates stratified training,
validation, and test sets. The pipelines learn preprocessing and model settings
from the training rows. Validation selects the model and cost-based cutoff. The
frozen model and cutoff are scored once on the reserved test rows.

The API tests cover input validation, matching category codes between training
and inference, threshold decisions, and serving with only the saved model files.

## 5. Results

### Validation

The validation table uses a **0.5 cutoff** for precision, recall, and error
counts. The random-ranking average precision reference is **0.2211**, the
validation positive fraction. Average precision and ROC AUC summarize ranking
across cutoffs. Depth-2 gradient boosting had the highest average precision.
[Validation report](reports/validation_results.json)

| Model | Precision | Recall | ROC AUC | Average precision | Missed defaults | False alerts |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Most-frequent dummy | 0.0000 | 0.0000 | 0.5000 | 0.2211 | 995 | 0 |
| Logistic regression | 0.6925 | 0.2422 | 0.7143 | 0.5032 | 754 | 107 |
| Balanced logistic regression | 0.3713 | 0.6352 | 0.7146 | 0.5005 | 363 | 1,070 |
| Gradient boosting, depth 2 | 0.6660 | 0.3588 | 0.7751 | 0.5497 | 638 | 179 |
| Gradient boosting, depth 3 | 0.6698 | 0.3568 | 0.7781 | 0.5447 | 640 | 175 |

### Threshold sensitivity

Each row gives the cheapest cutoff for its assumed missed-default cost relative
to a false alert. The cutoff comes from validation data.
[Sensitivity report](reports/threshold_sensitivity.csv)

| Relative cost | Best cutoff | Total validation cost | Missed defaults | False alerts |
| --- | ---: | ---: | ---: | ---: |
| 3× | 0.19934 | 1,829 | 346 | 791 |
| 5× | 0.17356 | 2,486 | 288 | 1,046 |
| 10× | 0.09103 | 3,133 | 39 | 2,743 |

### Final test

The single final test evaluated depth-2 gradient boosting on **4,500 rows** at
the frozen **0.17356** cutoff.
[Test report](reports/test_results.json) · [Confusion matrix](reports/confusion_matrix.png)

| Precision | Recall | ROC AUC | Average precision | Missed defaults | False alerts | Total cost |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.3972 | 0.7078 | 0.7772 | 0.5607 | 291 | 1,070 | 2,525 |

## 6. API usage

Run these from the repository root while the service is running. Use
`curl.exe` in Windows PowerShell if `curl` is an alias.

```sh
curl -sS http://127.0.0.1:8000/health
curl -sS -H "Content-Type: application/json" --data-binary "@examples/flag.json" http://127.0.0.1:8000/predict
curl -sS -H "Content-Type: application/json" --data-binary "@examples/no_flag.json" http://127.0.0.1:8000/predict
```

The response contains `risk_probability`, `decision`, `threshold`, and
`disclaimer`. The interactive API schema is available at
`http://127.0.0.1:8000/docs`. [Example requests](examples/README.md)

### Frontend

Open the root URL in your browser to load a synthetic preset or enter the 23
fields yourself. The page calls the same prediction API and shows the estimated
probability, the comparison with the saved cutoff, and the evaluation summary.

Screenshot placeholder: `assets/screenshot.png`

## 7. Live demo

[Live demo](https://loanguard-por1.onrender.com/) · [Interactive API docs](https://loanguard-por1.onrender.com/docs) · [Health check](https://loanguard-por1.onrender.com/health)

The live API returned a risk probability of **0.619** (`flag`) for [flag.json](examples/flag.json)
and **0.053** (`no_flag`) for [no_flag.json](examples/no_flag.json).

The [Render Blueprint](render.yaml) defines a free Docker web service with
`/health` as its health check. The free instance may take about a minute to
wake up after it has gone idle. [Render free-service documentation](https://render.com/docs/free)

## 8. Run locally and run tests

From the repository root in PowerShell with Python 3.11 installed:

```powershell
py -3.11 -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
.venv/Scripts/python.exe -m pytest
.venv/Scripts/python.exe -m uvicorn api.main:app
```

On Linux or macOS, use `python3.11 -m venv .venv` and
`.venv/bin/python` for the remaining commands. The API and tests use the
committed artifacts and require no dataset download.

With Docker:

```sh
docker build -t loanguard .
docker run --rm -p 8000:8000 loanguard
```

The container listens on `PORT` when supplied and defaults to port 8000.
For a file map and a phase-by-phase walkthrough, see [Project context](docs/PROJECT_CONTEXT.md).

## 9. Limitations

- The model uses credit card default records from Taiwan in 2005. The dataset contains no auto loans. [UCI Default of Credit Card Clients](https://doi.org/10.24432/C55S3H)
- Results come from one dataset, a single train/validation/test split, and a single final test run. Of the 4,500 test rows, 2,976 also appeared in the earlier 80/20 holdout. That earlier holdout was used only for a baseline metric and did not inform tuning.
- The 5:1 cost ratio is an assumption for this experiment. It does not establish a universal risk boundary. [Threshold sensitivity](reports/threshold_sensitivity.csv)
- No fairness analysis was conducted. The model uses `SEX`, `AGE`, `MARRIAGE`, and `EDUCATION`. Removing all four together changed validation average precision by only 0.0051. That small aggregate difference does not demonstrate fairness. [Ablation report](reports/ablation.json)
- This is a portfolio demo. Do not use it for real lending decisions.
