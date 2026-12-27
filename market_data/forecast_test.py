
import pandas as pd
import numpy as np
from pathlib import Path

# Load Google Trends data
data_file = Path(__file__).parent / "google_trends_2026.csv"

df = pd.read_csv(data_file, parse_dates=["date"])

products = [
    col for col in df.columns
    if col not in ["date", "isPartial"]
]

# Prepare 2027 weekly forecast
future_dates = pd.date_range(
    start="2027-01-03",
    end="2027-12-26",
    freq="W-SUN"
)

forecast_results = []

for product in products:

    series = pd.to_numeric(
        df[product],
        errors="coerce"
    ).dropna()

    if len(series) < 4:
        continue

    # Simple linear trend model
    x = np.arange(len(series))
    slope, intercept = np.polyfit(x, series.values, 1)

    future_x = np.arange(
        len(series),
        len(series) + len(future_dates)
    )

    predictions = intercept + slope * future_x

    # Keep Google Trends forecast within 0-100
    predictions = np.clip(predictions, 0, 100)

    for date, value in zip(future_dates, predictions):
        forecast_results.append({
            "date": date,
            "product": product,
            "forecast_search_interest": round(float(value), 2)
        })

forecast_df = pd.DataFrame(forecast_results)

output_file = Path(__file__).parent / "google_trends_2027_forecast.csv"

forecast_df.to_csv(output_file, index=False)

print("2027 forecast created successfully!")
print("Saved to:", output_file)
print(forecast_df.head(10))
