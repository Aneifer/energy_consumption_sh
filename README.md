# Smart Meter Energy Forecasting

## Overview
This project aims to predict energy consumption for smart homes using aggregated smart meter data from the **CKW Open Data** platform. By leveraging machine learning models, I forecast energy demand for the next 24–72 hours to help users optimize their energy usage and reduce peak loads.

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
