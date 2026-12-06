# Decision log

Each entry records the decision, why it was made, and the alternatives considered. **Planned** means the current baseline has yet to adopt that choice.

| Decision | Reason | Alternatives considered |
| --- | --- | --- |
| **Planned** — Stratify a 70/15/15 train, validation, and test split. | There is no usable row-level timeline. Stratification preserves the approximate default rate across sets. The separate validation set gives threshold selection its own data. | A chronological split would require reliable dates. An 80/20 split is simpler for a baseline. Cross-validation can help estimate variability. |
| **Implemented** — Fit learned preprocessing on training data only. | Fitting the scaler inside the pipeline keeps held-out averages and spreads out of training. Checking headers and selecting fixed columns can happen earlier because neither learns from the rows. | Scaling the whole table before splitting leaks information. Skipping scaling is possible, but feature scales vary widely. |
| **Planned** — Pick the threshold on validation data by minimizing `5 × false negatives + false positives`. | For this exercise, assign one missed default five times the cost of one false alarm. This is an assumed cost ratio for exploring tradeoffs. | Keep 0.5, maximize F1, or pick a minimum recall. Those rules reflect different priorities. |
| **Planned** — Use the final test set once after freezing the model and threshold. | Repeatedly changing settings based on test results would make the test part of development. The existing baseline holdout has already been evaluated. Any overlap with a revised test split should be disclosed. | Use cross-validation on development data, or collect a separate dataset for a genuinely fresh final test. |
| Use the original UCI workbook and check its exact headers. | Keeps the analysis tied to the source and catches layout changes early. | Use a repackaged CSV or an online dataset client. |
| Keep credit limit and 18 account-history fields. Exclude the ID and four demographic fields. | ID identifies a row. Limiting the baseline to account features keeps the input focused. This choice does not establish fairness because other features may act as proxies. | Keep demographic fields for a separate audit, or compare feature sets in later experiments. |
| Require finite numeric inputs and binary targets. | Rejecting invalid data makes problems visible before training or inference. | Impute missing values or add more validation once supported by the data and use case. |
| Use a stratified 80/20 holdout with seed 42 for the existing baseline. | A fixed seed makes the split repeatable. Stratification keeps both classes represented in similar proportions. | An unstratified holdout, repeated splits, or the planned three-way split. |
| Start with a scaled logistic regression pipeline. | It gives a simple reproducible baseline and bundles scaling with the classifier. | Compare a majority-class reference, a tree ensemble, or gradient boosting in a later phase. |
| Use a fixed 0.5 cutoff in the baseline and report ROC AUC, average precision, and balanced accuracy. | The fixed cutoff is easy to reproduce. Ranking metrics and class-specific performance provide more context than overall accuracy alone. | Report a confusion matrix, precision, recall, or a validation-selected cutoff. |
| Save the pipeline with joblib and load it during FastAPI startup. | Training and serving share preprocessing and the app can reuse the loaded model across requests. | Refit at startup, load per request, or use a separate serving system. |
| Use explicit Pydantic schemas and return 503 if the artifact is missing. | The contract catches malformed requests. The health route can still report whether the server has loaded the model. | Accept arbitrary JSON, or fail startup when the artifact is missing. |
| Use SQLite for a small analytical table. | Local SQL practice requires no separate database server. | Run the summary in pandas or use a server database such as PostgreSQL. |
| Pin dependencies and test with synthetic rows in GitHub Actions. | Pinned versions make the direct dependencies repeatable, and small fake data lets tests run without downloading UCI. | Use loose dependencies or download real data for every test run. |
| Ignore local data and exports while keeping the model eligible for Git. | The workbook and export can be recreated, and the model can be committed when packaging the service. | Use an artifact registry or a separate deployment download. |
| Keep the documentation beside the code and export a curated text bundle. | The documentation travels with the relevant Git revision. The bundle gives a future assistant the code and explanations without bundling datasets, binaries, or local settings. | Maintain a separate wiki or copy files into each chat manually. |

## Phase 1 — data profiling, SQL, and cleaning

| Decision | Reason | Alternatives considered |
| --- | --- | --- |
| Keep the demographics in the processed table while preserving the baseline feature selector. | Phase 2 can compare inputs with and without demographics using the same records. | Drop demographics at ingestion or enable them in the baseline immediately. |
| Map education 0, 5, and 6 to 4 and marriage 0 to 3. | The source documents the destination codes as other. Keeping these rows avoids guessing a more specific category. | Keep separate unknown codes or discard their rows. |
| Preserve numeric repayment codes and original headers. | The public documentation does not explain every observed status code. Source names keep reports traceable and match the existing baseline interface. | Relabel with a documented name mapping or recode status values after finding reliable definitions. |
| Keep repeated non-ID records and publish raw and processed profiles. | Matching feature values can belong to different clients. Comparing both stages shows where the duplicate count changes. | Deduplicate on observed values or profile only the processed data. |
| Use six aggregate SQLite queries with fixed age bands. | Each query answers one profiling question. The bands are descriptive and easy to reproduce. | Use equal-frequency age buckets or run the aggregations in pandas. |
| Mark the previous metrics report as superseded with a note. | The numbers remain available as historical context, and the filename still matches the training command and export references. | Rename the report to distinguish it by filename. |

See [measured cleaning decisions](cleaning_decisions.md) for the raw code frequencies and affected rows.
