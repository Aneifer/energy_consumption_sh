"""Clean the downloaded monthly files and merge them into one CSV file."""

import sys
from pathlib import Path

import pandas as pd

RAW_DATA_DIR = Path("data/raw-data")
OUTPUT_PATH = Path("data/cleaned-data/ckw_opendata_smartmeter_dataset_b_all.csv")
COLUMNS = ["area_code", "timestamp", "num_meter", "value_kwh"]


def clean(df: pd.DataFrame) -> pd.DataFrame:
    """Remove incomplete, impossible and duplicate readings."""
    df = df[COLUMNS].dropna()
    df = df[(df["num_meter"] > 0) & (df["value_kwh"] >= 0)]
    df = df.drop_duplicates(["area_code", "timestamp"], keep="last")
    return df.sort_values(["timestamp", "area_code"])


def main() -> None:
    files = sorted(RAW_DATA_DIR.glob("*.csv.gz"))
    if not files:
        sys.exit(f"No data in {RAW_DATA_DIR}. Run download_sh_data.py first.")

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    # Write month by month to keep memory usage low.
    for number, path in enumerate(files):
        raw = pd.read_csv(path)
        cleaned = clean(raw)
        print(f"{path.name}: kept {len(cleaned)} of {len(raw)} rows")
        first = number == 0
        cleaned.to_csv(OUTPUT_PATH, mode="w" if first else "a", header=first, index=False)
    print(f"Saved to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
