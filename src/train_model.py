"""Trainiert das Vorhersagemodell mit allen Daten außer den letzten vier Wochen."""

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
        sys.exit("Zu wenige Daten: Das Training braucht mindestens drei Monate.")
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(train(training), MODEL_PATH)
    print(f"Modell mit {len(training)} Stunden trainiert und unter {MODEL_PATH} gespeichert")


if __name__ == "__main__":
    main()
