import numpy as np
import pandas as pd
import pytest

import clean_sh_data
import evaluate_model
import features
import train_model


def measurements(days: int) -> pd.DataFrame:
    """Zwei Postleitzahlen mit Tages- und Wochenrhythmus und etwas Zufall."""
    times = pd.date_range("2024-01-01", periods=days * 96, freq="15min", tz="UTC")
    rhythm = 0.1 + 0.05 * np.sin(times.hour / 24 * 2 * np.pi) + 0.03 * (times.day_of_week >= 5)
    noise = np.random.default_rng(1).normal(0, 0.005, len(times))
    return pd.concat(
        pd.DataFrame(
            {
                "area_code": code,
                "timestamp": times.strftime("%Y-%m-%dT%H:%M:%S.000Z"),
                "num_meter": meters,
                "value_kwh": (rhythm + noise) * meters,
            }
        )
        for code, meters in {6000: 100, 6030: 300}.items()
    )


def test_clean_removes_unusable_rows():
    df = pd.DataFrame(
        {
            "area_code": [1, 1, 1, 1, 1],
            "timestamp": ["b", "a", "a", "c", "d"],
            "num_meter": [5, 5, 5, 0, 5],
            "value_kwh": [1.0, 2.0, 3.0, 1.0, None],
        }
    )
    cleaned = clean_sh_data.clean(df)
    assert cleaned["timestamp"].tolist() == ["a", "b"]
    assert cleaned["value_kwh"].tolist() == [3.0, 1.0]


def test_consumption_is_per_meter_and_skips_incomplete_hours():
    df = pd.DataFrame(
        {
            "timestamp": pd.date_range("2024-01-01", periods=6, freq="15min", tz="UTC"),
            "num_meter": 10,
            "value_kwh": 5.0,
        }
    )
    hourly = features.hourly_consumption(df)
    assert hourly.iloc[0] == pytest.approx(2.0)
    assert np.isnan(hourly.iloc[1])


def test_features_use_local_time_and_only_known_values():
    index = pd.date_range("2024-07-01", periods=400, freq="h", tz="UTC")
    table = features.build_features(pd.Series(range(400), index=index, dtype=float))
    first = table.iloc[0]
    assert first["hour"] == (table.index[0].hour + 2) % 24  # Sommerzeit
    assert first[features.TARGET] - first["lag_72"] == 72
    assert min(features.LAG_HOURS) >= 72


def test_split_keeps_test_period_out_of_training():
    table = features.build_features(features.hourly_consumption(measurements(90)))
    training, test = features.split(table)
    assert training.index.max() < test.index.min()
    assert len(test) == 28 * 24


@pytest.fixture
def workspace(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    clean_sh_data.RAW_DATA_DIR.mkdir(parents=True)
    return tmp_path


def test_whole_pipeline_beats_the_baseline(workspace):
    data = measurements(120)
    month = pd.to_datetime(data["timestamp"]).dt.strftime("%Y%m")
    for name, part in data.groupby(month):
        part.to_csv(clean_sh_data.RAW_DATA_DIR / f"{name}.csv.gz", index=False)

    clean_sh_data.main()
    train_model.main()
    evaluate_model.main()

    assert len(pd.read_csv(clean_sh_data.OUTPUT_PATH)) == len(data)
    assert features.MODEL_PATH.exists()
    assert features.METRICS_PATH.exists()


def test_evaluation_rejects_a_bad_model(workspace, monkeypatch):
    class BadModel:
        def predict(self, table):
            return np.zeros(len(table))

    test = features.build_features(features.hourly_consumption(measurements(60)))
    features.METRICS_PATH.parent.mkdir()
    monkeypatch.setattr(evaluate_model, "load_split", lambda: (test, test))
    monkeypatch.setattr(evaluate_model.joblib, "load", lambda path: BadModel())
    with pytest.raises(SystemExit, match="nicht besser"):
        evaluate_model.main()


def test_clean_stops_without_data(workspace):
    with pytest.raises(SystemExit, match="Keine Daten"):
        clean_sh_data.main()
