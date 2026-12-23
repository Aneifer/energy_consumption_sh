"""Bereitet die Messwerte für Training und Bewertung auf."""

from pathlib import Path

import pandas as pd

DATA_PATH = Path("data/cleaned-data/ckw_opendata_smartmeter_dataset_b_all.csv")
MODEL_PATH = Path("build/model.joblib")
METRICS_PATH = Path("build/metrics.json")

TARGET = "kwh_per_meter"
# Das Modell sagt bis zu 72 Stunden voraus. Jüngere Werte als 72 Stunden wären zum
# Zeitpunkt der Vorhersage unbekannt und dürfen deshalb nicht einfließen.
LAG_HOURS = [72, 168, 336]
BASELINE = "lag_168"  # derselbe Zeitpunkt vor einer Woche
FEATURES = ["hour", "weekday", "month", *(f"lag_{hours}" for hours in LAG_HOURS)]
TEST_PERIOD = pd.Timedelta(days=28)


def hourly_consumption(df: pd.DataFrame) -> pd.Series:
    """Berechnet den Verbrauch pro Smart Meter und Stunde.

    Pro Zähler, weil sonst jeder neu installierte Zähler wie Mehrverbrauch aussähe.
    """
    df = df.assign(timestamp=pd.to_datetime(df["timestamp"], utc=True))
    totals = df.groupby("timestamp")[["value_kwh", "num_meter"]].sum()
    per_quarter = totals["value_kwh"] / totals["num_meter"]
    # Stunden mit weniger als vier Viertelstunden bleiben leer, statt zu klein zu sein.
    return per_quarter.resample("h").sum(min_count=4).rename(TARGET)


def build_features(hourly: pd.Series) -> pd.DataFrame:
    # Menschen richten sich nach der Ortszeit, die Daten stehen in UTC.
    local = hourly.index.tz_convert("Europe/Zurich")
    table = pd.DataFrame(
        {TARGET: hourly, "hour": local.hour, "weekday": local.day_of_week, "month": local.month},
        index=hourly.index,
    )
    for hours in LAG_HOURS:
        table[f"lag_{hours}"] = hourly.shift(hours)
    return table.dropna()


def split(table: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Trennt die letzten vier Wochen ab. Sie dienen nur zur Bewertung."""
    cutoff = table.index.max() - TEST_PERIOD
    return table[table.index <= cutoff], table[table.index > cutoff]


def load_split() -> tuple[pd.DataFrame, pd.DataFrame]:
    columns = ["timestamp", "num_meter", "value_kwh"]
    return split(build_features(hourly_consumption(pd.read_csv(DATA_PATH, usecols=columns))))
