# Decision log

Each entry records the decision, why it was made, and the alternatives considered.

| Decision | Reason | Alternatives considered |
| --- | --- | --- |
| **Implemented** — Stratify a 70/15/15 train, validation, and test split. | There is no usable row-level timeline. Stratification preserves the approximate default rate across sets. The separate validation set gives threshold selection its own data. | A chronological split would require reliable dates. An 80/20 split is simpler for a baseline. Cross-validation can help estimate variability. |
| **Implemented** — Fit learned preprocessing on training data only. | Fitting the scaler inside the pipeline keeps held-out averages and spreads out of training. Checking headers and selecting fixed columns can happen earlier because neither learns from the rows. | Scaling the whole table before splitting leaks information. Skipping scaling is possible, but feature scales vary widely. |
| **Implemented** — Pick the threshold on validation data by minimizing `5 × false negatives + false positives`. | For this exercise, assign one missed default five times the cost of one false alarm. This is an assumed cost ratio for exploring tradeoffs. | Keep 0.5, maximize F1, or pick a minimum recall. Those rules reflect different priorities. |
| **Implemented** — Use the final test set once after freezing the model and threshold. | Repeatedly changing settings based on test results would make the test part of development. The existing baseline holdout has already been evaluated. Any overlap with a revised test split should be disclosed. | Use cross-validation on development data, or collect a separate dataset for a genuinely fresh final test. |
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

## Phase 2 modeling and evaluation

| Decision | Reason | Alternatives considered |
| --- | --- | --- |
| Compare five candidate pipelines on validation average precision. Also report trapezoidal PR-AUC. | Average precision summarizes the precision-recall tradeoff for the minority class and avoids choosing a cutoff first. Report both because the two curve summaries use different calculations. With constant scores, the dummy's average precision equals prevalence, while trapezoidal interpolation to the curve endpoint makes its PR-AUC look higher. | Select by ROC AUC or by cost at a tuned cutoff. |
| Compare boosting depths 2 and 3 and keep other boosting settings at their defaults. | A small search compares simpler and slightly more complex trees while keeping runtime manageable. | Tune learning rate and number of trees or use histogram boosting. |
| Report all candidate and ablation classification metrics at 0.5. | A shared cutoff makes those tables comparable. The winning pipeline has a separately selected operational cutoff. | Tune an individual cutoff for every candidate and ablation arm. |
| Select the highest cutoff when several have equal cost. | It produces the fewest alerts among tied choices. Check all distinct validation scores and one cutoff above the maximum so the search can also flag no clients. | Break ties by higher recall or search only a grid. |
| Use the full-input winning pipeline for final testing and treat ablation as diagnostic. | Both ablation arms share the winner's model settings. The group removal isolates the effect of removing those fields together on this validation split. | Choose an ablation arm as an additional model-selection step or compare each demographic separately. |
| Use validation average precision for boosting permutation importance, with five repeats and seed 42. | Repeating each shuffle shows variability. Scoring on validation measures what happens on rows outside the fit. | Use training importance or inspect tree split counts. |
| Archive the old report, compress the final pipeline, and record the test run in a guard file. | History remains available and the saved artifact stays compact. A repeat invocation using the same report path exits before evaluation. | Delete the old report or rely on a manual reminder to avoid reruns. |
| Keep the existing serving contract separate from Phase 2 evaluation. | The Phase 2 winner uses demographics and an independently chosen cutoff. Existing API tests exercise their earlier input contract using synthetic data. | Change request schemas and threshold loading in a later phase. |

## Phase 3 prediction API, tests, and CI

| Decision | Reason | Alternatives considered |
| --- | --- | --- |
| Use fitted feature names for record construction and check the metadata and request schema against them at startup. | The fitted order is the source of truth, and incompatible files fail early. | Trust the count or hard-code a second independent feature list in inference. |
| Share a pure demographic cleanup function between training data preparation and inference. | Raw codes can be accepted by the API while the fitted encoder receives the same codes and integer dtypes as training. | Repeat the mappings in the API or require callers to send only cleaned codes. |
| Point the app to an artifact directory and keep the loaded pair in app state. | One directory keeps both inputs together, and app state gives each app instance its own artifacts. | Configure two paths or load files for every request. |
| Report unavailable artifacts with false and a null threshold on health, and HTTP 503 for prediction. Fail startup for inconsistent artifacts. | The app can expose health when a file is missing, while mismatched metadata is a configuration error. | Fail startup for every missing file, or continue with defaults. |
| Exercise API tests against the committed model and test direct prediction with a tiny fitted pipeline. | Tests cover the real artifact contract and can run without the UCI data. | Build a fixture artifact for every API test. |

## Phase 4 deployment preparation and README

| Decision | Reason | Alternatives considered |
| --- | --- | --- |
| Use an allowlist in the Docker build context and copy the two artifact files explicitly. | Local datasets and generated files stay outside the build, while source and the matching artifacts are available at startup. | Use a blocklist alone or copy the full repository. |
| Use a named system user and a shell command that replaces itself with Uvicorn. | The API needs no root privileges. The shell expands PORT and Uvicorn receives shutdown signals directly. | Use a numeric UID or a separate launch script. |
| Use a checked-in Render Blueprint with a placeholder URL. | The Docker runtime, free plan, and health route are recorded together without provisioning a hosted service. | Document manual dashboard settings. |
| Use two synthetic requests to show the two outcomes of the frozen cutoff. | Readers can reproduce API behavior without sharing any client record. | Copy example rows from the workbook or supply just one request. |

## Phase 5 frontend

| Decision | Reason | Alternatives considered |
| --- | --- | --- |
| Render empty fields initially and provide two synthetic presets. | The page makes it clear when the user has entered data and when the form is showing one of the examples. | Load the high-risk example on startup. |
| Add the unusual raw options only when the high-risk preset needs them. | The preset sends the exact checked-in values while the ordinary dropdown choices stay readable. | Substitute cleaned codes in the preset or show undocumented codes by default. |
| Publish a generated JSON subset of evaluation reports. | The browser can show saved metrics without including the reports directory in the image. The test catches stale values. | Hard-code metrics in the page or copy all reports into the image. |
| Use a textual threshold and a visual marker on the probability bar. | The cutoff stays understandable without relying on a color or visual comparison. | Show only a score or only a decision badge. |
