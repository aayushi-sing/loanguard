"""Export the saved evaluation metrics needed by the browser."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def build_stats(reports: Path) -> dict[str, dict[str, float | int]]:
    test = json.loads((reports / "test_results.json").read_text(encoding="utf-8"))
    validation = json.loads((reports / "validation_results.json").read_text(encoding="utf-8"))
    models = validation["models"]
    return {
        "test": {
            key: test[key]
            for key in ("threshold", "precision", "recall", "average_precision",
                        "false_negatives", "false_positives")
        },
        "validation": {
            "selected_average_precision": models[validation["selected_model"]]["average_precision"],
            "dummy_average_precision": models["dummy"]["average_precision"],
        },
    }


def main() -> None:
    stats = build_stats(ROOT / "reports")
    (ROOT / "frontend/stats.json").write_text(json.dumps(stats, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
