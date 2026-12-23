"""Bewertet das Modell. Bricht ab, wenn es schlechter ist als eine einfache Faustregel."""

import json
import sys

import joblib
import pandas as pd
from sklearn.metrics import root_mean_squared_error

from features import BASELINE, FEATURES, METRICS_PATH, MODEL_PATH, TARGET, load_split


def evaluate(model, table: pd.DataFrame) -> dict[str, float | str]:
    """Vergleicht das Modell mit der Regel "wie zur selben Zeit vor einer Woche"."""
    return {
        "test_start": table.index.min().isoformat(),
        "test_end": table.index.max().isoformat(),
        "rmse_model": root_mean_squared_error(table[TARGET], model.predict(table[FEATURES])),
        "rmse_baseline": root_mean_squared_error(table[TARGET], table[BASELINE]),
    }


def main() -> None:
    _, test = load_split()
    metrics = evaluate(joblib.load(MODEL_PATH), test)
    METRICS_PATH.write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(metrics, indent=2))
    if metrics["rmse_model"] >= metrics["rmse_baseline"]:
        sys.exit("Das Modell ist nicht besser als die Faustregel und wird nicht veröffentlicht.")


if __name__ == "__main__":
    main()
