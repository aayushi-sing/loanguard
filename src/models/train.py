import argparse
import json
from pathlib import Path
from typing import TypedDict

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import ConfusionMatrixDisplay
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src.data.ingestion import TARGET
from src.data.preprocessing import FEATURES, PROCESSED_PATH, prepare_dataset
from src.models.evaluate import classification_metrics, minimum_cost_threshold
from src.models.predict import MODEL_PATH

SEED = 42
CATEGORICAL = ("SEX", "EDUCATION", "MARRIAGE")
DEMOGRAPHICS = (*CATEGORICAL, "AGE")
MODEL_COLUMNS = (*FEATURES, *DEMOGRAPHICS)
CANDIDATES = (
    "dummy", "logistic_unweighted", "logistic_balanced",
    "gradient_boosting_depth_2", "gradient_boosting_depth_3",
)


class SplitIndices(TypedDict):
    train: list[int]
    validation: list[int]
    test: list[int]


def split_indices(labels: pd.Series) -> SplitIndices:
    train, holdout = train_test_split(
        np.arange(len(labels)), test_size=0.30, stratify=labels, random_state=SEED,
    )
    validation, test = train_test_split(
        holdout, test_size=0.5, stratify=labels.iloc[holdout], random_state=SEED,
    )
    return {"train": train.tolist(), "validation": validation.tolist(), "test": test.tolist()}


def build_pipeline(name: str, columns: tuple[str, ...]) -> Pipeline:
    numeric = [column for column in columns if column not in CATEGORICAL]
    categorical = [column for column in CATEGORICAL if column in columns]
    numeric_transform = "passthrough"
    if name.startswith("logistic"):
        numeric_transform = StandardScaler()
        estimator = LogisticRegression(
            class_weight="balanced" if name == "logistic_balanced" else None,
            max_iter=1000, random_state=SEED,
        )
    elif name == "dummy":
        estimator = DummyClassifier(strategy="most_frequent")
    else:
        depth = int(name.rsplit("_", 1)[-1])
        estimator = GradientBoostingClassifier(max_depth=depth, random_state=SEED)

    transform = ColumnTransformer([
        ("numeric", numeric_transform, numeric),
        ("categorical", OneHotEncoder(handle_unknown="ignore", sparse_output=False), categorical),
    ])
    return Pipeline([("preprocessing", transform), ("classifier", estimator)])


def train_and_evaluate(frame: pd.DataFrame) -> tuple[Pipeline, dict]:
    """Keep the existing synthetic API test helper on its 19-field input contract."""
    features, labels = prepare_dataset(frame)
    indices = split_indices(labels)
    train, validation = indices["train"], indices["validation"]
    model = build_pipeline("logistic_unweighted", FEATURES)
    model.fit(features.iloc[train], labels.iloc[train])
    probabilities = model.predict_proba(features.iloc[validation])[:, 1]
    return model, classification_metrics(labels.iloc[validation], probabilities)


def write_json(path: Path, record: object) -> None:
    path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")


def feature_importance_table(
    models: dict[str, Pipeline], features: pd.DataFrame, labels: pd.Series,
    results: dict[str, dict],
) -> pd.DataFrame:
    rows = []
    for name in ("logistic_unweighted", "logistic_balanced"):
        model = models[name]
        names = model.named_steps["preprocessing"].get_feature_names_out()
        coefficients = model.named_steps["classifier"].coef_[0]
        rows.extend(
            {"model": name, "method": "logistic_coefficient", "feature": feature, "value": value}
            for feature, value in zip(names, coefficients)
        )
    best_boost = max(CANDIDATES[3:], key=lambda name: results[name]["average_precision"])
    importance = permutation_importance(
        models[best_boost], features, labels, scoring="average_precision",
        n_repeats=5, random_state=SEED,
    )
    rows.extend(
        {"model": best_boost, "method": "validation_permutation_ap_drop",
         "feature": feature, "value": value, "std": spread}
        for feature, value, spread in zip(features, importance.importances_mean, importance.importances_std)
    )
    return pd.DataFrame(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description="Train, select, and evaluate Phase 2 models.")
    parser.add_argument("--input", type=Path, default=PROCESSED_PATH)
    parser.add_argument("--artifacts", type=Path, default=MODEL_PATH.parent)
    parser.add_argument("--reports", type=Path, default=Path("reports"))
    args = parser.parse_args()

    test_log = args.reports / "test_evaluation.log"
    if test_log.exists() or (args.reports / "test_results.json").exists():
        parser.error("Final test evaluation already started for this report directory.")

    frame = pd.read_csv(args.input)
    _, labels = prepare_dataset(frame)
    features = frame.loc[:, list(MODEL_COLUMNS)]
    indices = split_indices(labels)
    args.artifacts.mkdir(parents=True, exist_ok=True)
    args.reports.mkdir(parents=True, exist_ok=True)
    write_json(args.artifacts / "split_indices.json", indices)
    for name, rows in indices.items():
        split_labels = labels.iloc[rows]
        print(f"{name}: {len(rows):,} rows; class counts {split_labels.value_counts().sort_index().to_dict()}; "
              f"positive rate {split_labels.mean():.2%}", flush=True)

    train, validation = indices["train"], indices["validation"]
    train_x, train_y = features.iloc[train], labels.iloc[train]
    validation_x, validation_y = features.iloc[validation], labels.iloc[validation]
    baseline = float(validation_y.mean())
    print(f"Random ranking PR baseline (validation positive rate): {baseline:.2%}", flush=True)

    models = {}
    validation_results = {}
    validation_scores = {}
    for name in CANDIDATES:
        print(f"Fitting {name}", flush=True)
        models[name] = build_pipeline(name, MODEL_COLUMNS).fit(train_x, train_y)
        validation_scores[name] = models[name].predict_proba(validation_x)[:, 1]
        validation_results[name] = classification_metrics(validation_y, validation_scores[name])

    winner = max(CANDIDATES, key=lambda name: validation_results[name]["average_precision"])
    model = models[winner]
    write_json(args.reports / "validation_results.json", {
        "positive_rate_random_pr_baseline": baseline,
        "threshold": 0.5,
        "selection_metric": "average_precision",
        "selected_model": winner,
        "models": validation_results,
    })

    # Five times the cost of a false alert is an assumption, not a measured business cost.
    sensitivity = [
        minimum_cost_threshold(validation_y, validation_scores[winner], ratio)
        for ratio in (3, 5, 10)
    ]
    pd.DataFrame(sensitivity).to_csv(args.reports / "threshold_sensitivity.csv", index=False)
    chosen = sensitivity[1]
    threshold = float(chosen["threshold"])

    reduced = build_pipeline(winner, FEATURES).fit(train_x, train_y)
    reduced_scores = reduced.predict_proba(validation_x)[:, 1]
    without = classification_metrics(validation_y, reduced_scores)
    with_group = validation_results[winner]
    write_json(args.reports / "ablation.json", {
        "model": winner,
        "removed_as_group": list(DEMOGRAPHICS),
        "threshold": 0.5,
        "with_demographics": with_group,
        "without_demographics": without,
        "with_minus_without": {
            key: value - without[key] for key, value in with_group.items() if key != "confusion_matrix"
        },
    })
    feature_importance_table(models, validation_x, validation_y, validation_results).to_csv(
        args.reports / "feature_importance.csv", index=False,
    )

    write_json(args.artifacts / "threshold.json", {
        "model": winner, "threshold": threshold, "comparison": ">=",
        "features": list(MODEL_COLUMNS), "validation_cost": chosen["total_cost"],
        "missed_default_cost": 5, "false_alert_cost": 1,
    })
    joblib.dump(model, args.artifacts / MODEL_PATH.name, compress=3)

    # Create an exclusive marker so reruns cannot silently reassess this report's test set.
    with test_log.open("x", encoding="utf-8") as audit:
        audit.write("Final test evaluation started after model and threshold were frozen.\n")
        audit.flush()
        test = indices["test"]
        test_y = labels.iloc[test]
        scores = model.predict_proba(features.iloc[test])[:, 1]
        metrics = classification_metrics(test_y, scores, threshold)
        write_json(args.reports / "test_results.json", {
            "model": winner, "threshold": threshold, "row_count": len(test),
            "total_cost": 5 * metrics["false_negatives"] + metrics["false_positives"],
            **metrics,
        })
        display = ConfusionMatrixDisplay(np.array(metrics["confusion_matrix"]),
                                         display_labels=["No default", "Default"])
        display.plot(cmap="Blues", colorbar=False)
        display.ax_.set_title("LoanGuard final test confusion matrix")
        display.figure_.savefig(args.reports / "confusion_matrix.png", dpi=140, bbox_inches="tight")
        audit.write("Final test set evaluated once. Reports saved.\n")
    print("Final test set evaluated once.", flush=True)


if __name__ == "__main__":
    main()
