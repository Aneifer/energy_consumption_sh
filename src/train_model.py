"""Train the forecast model on all data except the last four weeks."""

import sys

import joblib
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor

from features import FEATURES, MODEL_PATH, TARGET, load_split


def train(table: pd.DataFrame) -> HistGradientBoostingRegressor:
    return HistGradientBoostingRegressor(random_state=42).fit(table[FEATURES], table[TARGET])


def main() -> None:
    training, _ = load_split()
    if training.empty:
        sys.exit("Not enough data: training needs at least three months.")
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(train(training), MODEL_PATH)
    print(f"Trained on {len(training)} hours, saved to {MODEL_PATH}")


if __name__ == "__main__":
    main()
