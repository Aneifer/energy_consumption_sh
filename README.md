# Smart Meter Energy Forecasting

## Overview
This project predicts the energy consumption of households up to 72 hours ahead, so that they can shift their usage and reduce peak loads. The data are smart meter readings per postal code from **CKW Open Data** in Switzerland.

In the last four weeks of data (until 20 December 2026), the model was off by 0.042 kWh per meter and hour (RMSE). Repeating the value from the week before was off by 0.058 kWh.

Updated: December 2026

## Data Sources
- **Smart Meter Data**: Aggregated consumption data per location code.
- **Calendar Data**: Differentiation between weekdays and weekends.

## Features
- **Data Pipeline**: Runs on GitHub Actions every month. It downloads the last 24 months, cleans them, trains the model and evaluates it.
- **Forecasting Model**: Predicts the hourly consumption per smart meter up to 72 hours ahead.
- **Quality Check**: The model is only published if it beats a simple rule: "same as at this time a week ago". The last four weeks are kept out of the training for this comparison.

## Run it locally
```bash
pip install -r requirements-dev.txt
pytest
python src/download_sh_data.py --months 24   # leave out --months to download everything
python src/clean_sh_data.py
python src/train_model.py
python src/evaluate_model.py
```
The model and its scores (`metrics.json`) are saved in `build/`. On GitHub they are attached to each successful run as `forecast-model`.
