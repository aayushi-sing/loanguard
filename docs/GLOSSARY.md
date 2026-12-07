# Glossary

| Term | Plain-English meaning | LoanGuard example |
| --- | --- | --- |
| Feature | A piece of information the model receives. | `LIMIT_BAL` is the client's credit limit. |
| Label or target | The answer the model learns to predict. | `default payment next month` is 1 for default. |
| Class imbalance | One outcome appears more often than the other. | 6,636 of 30,000 rows are defaults, so a model that always predicts no default gets 77.88% accuracy. |
| Accuracy | The fraction of all predictions that are correct. | Predicting no default for everybody gets the 23,364 non-default rows right and misses all defaults. |
| True positive | A default that was correctly flagged. | The model flags a client who did default. |
| False negative | A default that the model missed. | A client who defaulted received a score below the cutoff. |
| False positive | A false alarm for a client who did not default. | A client who paid received a score above the cutoff. |
| True negative | A non-default that was correctly left unflagged. | The client paid and the model predicted no default. |
| Confusion matrix | A table of the four kinds of correct and incorrect predictions. | It shows missed defaults and false alarms at the 0.5 baseline cutoff. |
| Precision | Of all flagged clients, the fraction who actually defaulted. | If 8 of 10 flagged clients default, precision is 80%. |
| Recall | Of all clients who defaulted, the fraction the model flagged. | Catching 8 out of 20 actual defaults gives 40% recall. |
| PR-AUC | An area summary of the precision–recall curve across cutoffs. The exact result depends on the calculation method. | LoanGuard reports average precision as its precision–recall summary. |
| Average precision | A weighted average of precision across thresholds, with weights based on changes in recall. | The baseline scored about 0.492 on the holdout. |
| ROC AUC | Measures how well the model ranks defaults above non-defaults across cutoffs. | The baseline scored about 0.706 on the holdout. |
| Balanced accuracy | The average of the correct prediction rate for each class. | Always predicting no default gives 0% default recall and 100% non-default recall, averaging to 50%. |
| Threshold | The score at or above which the model predicts default. | The baseline flags a score of 0.52 because the cutoff is 0.5. |
| Cost ratio | How much one kind of mistake counts relative to another. | The planned rule counts one missed default the same as five false alarms. |
| Baseline | A starting model or rule for comparison. | Later models can be compared with the scaled logistic regression. |
| Logistic regression | A classifier that combines inputs and turns the result into a score between 0 and 1. | LoanGuard uses payment and credit history to score next-month default. |
| Stratified split | Divides the data while keeping class proportions roughly alike. | Defaults make up about 22% of both sides of the baseline split. |
| Training set | Rows used to learn settings from data. | The scaler learns typical feature values only from training rows. |
| Validation set | Rows reserved for choosing settings after training. | In the planned workflow, try different cutoffs here and compare their costs. |
| Test set | Rows reserved for a final check after development choices are frozen. | In the planned workflow, report test scores after choosing the cutoff on validation data. |
| Data leakage | Information from outside training influences what the model learns or how settings are chosen. | Fitting the scaler on test rows would leak their distributions into training. |
| Standardization | Rescaling values based on a learned average and spread. | This puts large bill amounts and small payment-status codes on more comparable numeric scales. |
| Pipeline | A sequence of fitted steps applied together. | LoanGuard bundles its scaler and logistic regression so the API applies both in order. |
| Artifact | A saved output created by a program. | `artifacts/model.joblib` contains the fitted pipeline. |
| API endpoint | A route a client calls to get information or perform an action. | `POST /predict` accepts one account and returns its score. |
| Pydantic | A Python library that checks data against a declared schema. | `CreditCardRecord` requires all 19 features as integers. |
| SQLite | A database engine that can store tables in a local file. | The SQL query counts defaults in the `credit_cards` table. |
| Fairness audit | A check for differences in behavior or outcomes across relevant groups. | A future audit could compare missed-default rates by age group where sample sizes support it. |
| Domain shift | A difference between training data and the data a model encounters later. | A historical credit card model might behave differently on modern auto loan applicants. |
| Continuous integration (CI) | Automated checks that run when code changes. | GitHub Actions runs pytest on pushes and pull requests. |
| Schema | The names and types of fields in a table. | The raw profile lists 25 columns, including integer `ID`. |
| Data type (dtype) | The storage type pandas assigns to a column. | The workbook's `AGE` column reads as `int64`. |
| Duplicate row | A row with the same values in every compared column as an earlier row. | Excluding ID reveals 35 repeated rows in this dataset. |
| Recoding | Replacing selected category values using a fixed rule. | Education 0, 5, and 6 become the other category, 4. |
| Ordinal value | A value with an order that need not have evenly spaced meanings. | The pipeline keeps the observed repayment codes, including -2, -1, and 0, as numbers. |
| Aggregate | A summary calculated from multiple rows. | SQLite uses `AVG` on the 0/1 target to find each group's default rate. |
| CASE WHEN | SQL syntax for assigning a value based on a condition. | Ages 30 through 39 get the label `30-39`. |
| Superseded report | An older report kept for reference whose results belong to an earlier workflow. | The earlier 80/20 baseline report was archived when Phase 2 replaced it. |
| One-hot encoding | Turns a category into separate yes-or-no columns. | Education code 4 activates the column for the other category. |
| ColumnTransformer | Applies different transformations to named sets of columns. | The logistic pipeline scales age and one-hot encodes education. |
| Class weight | Makes examples from one class count differently when fitting. | Balanced logistic regression gives default records more influence because they occur less often. |
| Dummy classifier | A simple rule that gives a reference score. | The most-frequent dummy predicts no default for every client. |
| Ablation | Removes a set of inputs and repeats an experiment to measure the difference. | Phase 2 removes all four demographics as a group. |
| Coefficient | A learned number that describes how a logistic model uses an input. | A positive standardized input coefficient increases the model's default log-odds as the input rises. |
| Permutation importance | Measures how much a score falls when a feature's values are shuffled. | Shuffle validation repayment status and measure the change in average precision. |
| Holdout | A set of rows reserved for checking how well a model generalizes. | Phase 2 reserves 4,500 rows for the final test. |
| Strict validation | Checks the submitted type and range without silently converting it. | An AGE value of "25" returns HTTP 422, while integer 25 is accepted. |
| Lifespan | FastAPI's setup and teardown period around serving requests. | LoanGuard loads the model and threshold once before serving requests. |
| Input contract | The agreed names, types, and constraints for model inputs. | A request needs 23 integer fields, including PAY_0 and excluding ID. |
| Inference | Using a fitted model to score new input. | The API scores one validated account from its JSON fields. |
| Health endpoint | A route that reports whether a service can do its work. | GET /health shows whether the model pair loaded and which cutoff is active. |
| Docker image | A package of the files and dependencies needed to start an application. | LoanGuard's image contains Uvicorn, the API, and the two model artifacts. |
| Container | A running instance of an image. | The LoanGuard container serves /health and /predict. |
| Build context | Files available for Docker to copy at build time. | .dockerignore keeps the raw workbook out of the build context. |
| Non-root user | A user account without administrator privileges. | Uvicorn runs as appuser in the image. |
| Blueprint | A file that declares how a hosting service should be configured. | render.yaml specifies a free Docker web service and /health. |
| Cold start | The wait while an idle service starts again. | A free Render instance may take about a minute to wake up. |
| Static asset | A file served to the browser as it exists on disk. | FastAPI serves styles.css under /static. |
| Same origin | The same scheme, hostname, and port serving the page and its requests. | The page fetches /predict and /static/stats.json from the LoanGuard host. |
| Request timeout | A limit on how long the client waits for a response. | The LoanGuard frontend gives prediction requests 90 seconds. |
| Calibration | How closely predicted probabilities match observed outcome frequencies. | LoanGuard did not check whether clients scored near 20% defaulted about one time in five. |
