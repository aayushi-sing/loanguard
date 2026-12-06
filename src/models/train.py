import argparse
import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import StandardScaler

from src.data.preprocessing import PROCESSED_PATH, prepare_dataset
from src.models.evaluate import classification_metrics
from src.models.predict import MODEL_PATH


def fit_model(features: pd.DataFrame, labels: pd.Series) -> Pipeline:
    # Fit scaling inside the pipeline so inference uses the training statistics.
    model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
    return model.fit(features, labels)


def train_and_evaluate(frame: pd.DataFrame) -> tuple[Pipeline, dict[str, float]]:
    features, labels = prepare_dataset(frame)
    train_x, test_x, train_y, test_y = train_test_split(
        features, labels, test_size=0.2, random_state=42, stratify=labels
    )
    model = fit_model(train_x, train_y)
    return model, classification_metrics(test_y, model.predict_proba(test_x)[:, 1])


def main() -> None:
    parser = argparse.ArgumentParser(description="Train and evaluate the baseline model.")
    parser.add_argument("--input", type=Path, default=PROCESSED_PATH)
    parser.add_argument("--model", type=Path, default=MODEL_PATH)
    parser.add_argument("--report", type=Path, default=Path("reports/metrics.json"))
    args = parser.parse_args()
    model, metrics = train_and_evaluate(pd.read_csv(args.input))
    args.model.parent.mkdir(parents=True, exist_ok=True)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, args.model)
    report = json.dumps(metrics, indent=2)
    args.report.write_text(report + "\n", encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
