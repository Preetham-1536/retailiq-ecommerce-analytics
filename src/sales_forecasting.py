import sqlite3
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DB_FILE = BASE_DIR / "data" / "ecommerce.db"
OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

CSV_OUTPUT = OUTPUT_DIR / "sales_forecast.csv"
HTML_OUTPUT = OUTPUT_DIR / "sales_forecast.html"

print("RETAILIQ - MONTHLY SALES FORECASTING")

# 1. Load monthly sales from SQLite
query = """
SELECT
    YearMonth,
    SUM(TotalSales) AS MonthlySales
FROM transactions
GROUP BY YearMonth
ORDER BY YearMonth;
"""

with sqlite3.connect(DB_FILE) as conn:
    df = pd.read_sql_query(query, conn)

df["YearMonth"] = pd.to_datetime(df["YearMonth"], format="%Y-%m")

# 2. Exclude incomplete December 2011
# Train only on December 2010 to November 2011
training_data = df.iloc[:-1].copy()

if len(training_data) < 6:
    raise ValueError("Insufficient monthly data for forecasting.")

# 3. Build trend-based linear regression
training_data["MonthIndex"] = np.arange(len(training_data))

X = training_data["MonthIndex"].values
y = training_data["MonthlySales"].values

slope, intercept = np.polyfit(X, y, 1)

# 4. Forecast January to March 2012
forecast_indices = np.arange(len(training_data) + 1,
                             len(training_data) + 4)

forecast_values = slope * forecast_indices + intercept
forecast_values = np.maximum(forecast_values, 0)

forecast_dates = pd.date_range(
    start="2012-01-01",
    periods=3,
    freq="MS"
)

forecast_df = pd.DataFrame({
    "Month": forecast_dates,
    "ForecastSales": np.round(forecast_values, 2)
})

forecast_df.to_csv(CSV_OUTPUT, index=False)

# 5. Create visualization
fig = go.Figure()

fig.add_trace(go.Scatter(
    x=training_data["YearMonth"],
    y=training_data["MonthlySales"],
    mode="lines+markers",
    name="Historical Sales"
))

fig.add_trace(go.Scatter(
    x=forecast_df["Month"],
    y=forecast_df["ForecastSales"],
    mode="lines+markers",
    name="Forecast Sales",
    line=dict(dash="dash")
))

fig.update_layout(
    title="RetailIQ - Monthly Sales Forecast",
    title_x=0.5,
    xaxis_title="Month",
    yaxis_title="Sales Revenue (£)",
    template="plotly_white",
    hovermode="x unified",
    height=600
)

fig.write_html(HTML_OUTPUT)

# 6. Display results
print("\nHISTORICAL DATA")
print("Training months:", len(training_data))
print("Training period:",
      training_data["YearMonth"].min().strftime("%Y-%m"),
      "to",
      training_data["YearMonth"].max().strftime("%Y-%m"))

print("\nNEXT 3 MONTHS SALES FORECAST")
print(forecast_df.to_string(index=False))

print("\nForecast CSV:", CSV_OUTPUT)
print("Forecast chart:", HTML_OUTPUT)
print("\nSales forecasting completed successfully!")