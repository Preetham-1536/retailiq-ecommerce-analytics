
import sqlite3
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DB_FILE = BASE_DIR / "data" / "ecommerce.db"
OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

CSV_OUTPUT = OUTPUT_DIR / "forecast_evaluation.csv"
HTML_OUTPUT = OUTPUT_DIR / "forecast_evaluation.html"

print("RETAILIQ - FORECAST MODEL EVALUATION")

# 1. Load monthly revenue
query = """
SELECT
    YearMonth,
    SUM(TotalSales) AS ActualSales
FROM transactions
GROUP BY YearMonth
ORDER BY YearMonth;
"""

with sqlite3.connect(DB_FILE) as conn:
    df = pd.read_sql_query(query, conn)

df["YearMonth"] = pd.to_datetime(
    df["YearMonth"], format="%Y-%m"
)

# Exclude incomplete December 2011
df = df.iloc[:-1].copy().reset_index(drop=True)

if len(df) != 12:
    raise ValueError(
        f"Expected 12 complete months, found {len(df)}."
    )

# 2. Time-based train-test split
train = df.iloc[:9].copy()
test = df.iloc[9:].copy()

X_train = np.arange(len(train))
y_train = train["ActualSales"].values

X_test = np.arange(len(train), len(train) + len(test))
y_test = test["ActualSales"].values

# 3. Train linear regression trend model
slope, intercept = np.polyfit(X_train, y_train, 1)

predictions = slope * X_test + intercept
predictions = np.maximum(predictions, 0)

# 4. Calculate evaluation metrics
errors = y_test - predictions

mae = np.mean(np.abs(errors))
rmse = np.sqrt(np.mean(errors ** 2))
mape = np.mean(np.abs(errors / y_test)) * 100

# 5. Save actual vs predicted results
evaluation_df = pd.DataFrame({
    "Month": test["YearMonth"].dt.strftime("%Y-%m"),
    "ActualSales": np.round(y_test, 2),
    "PredictedSales": np.round(predictions, 2),
    "AbsoluteError": np.round(np.abs(errors), 2),
    "PercentageError": np.round(
        np.abs(errors / y_test) * 100, 2
    )
})

evaluation_df.to_csv(CSV_OUTPUT, index=False)

# 6. Create comparison chart
fig = go.Figure()

fig.add_trace(go.Scatter(
    x=test["YearMonth"],
    y=y_test,
    mode="lines+markers",
    name="Actual Sales"
))

fig.add_trace(go.Scatter(
    x=test["YearMonth"],
    y=predictions,
    mode="lines+markers",
    name="Predicted Sales",
    line=dict(dash="dash")
))

fig.update_layout(
    title="RetailIQ - Actual vs Predicted Sales",
    title_x=0.5,
    xaxis_title="Month",
    yaxis_title="Sales Revenue (£)",
    template="plotly_white",
    hovermode="x unified",
    height=600
)

fig.write_html(HTML_OUTPUT)

# 7. Display evaluation
print("\nTRAIN-TEST DETAILS")
print("Training months:", len(train))
print("Testing months:", len(test))
print(
    "Training period:",
    train["YearMonth"].min().strftime("%Y-%m"),
    "to",
    train["YearMonth"].max().strftime("%Y-%m")
)

print("\nACTUAL VS PREDICTED SALES")
print(evaluation_df.to_string(index=False))

print("\nMODEL PERFORMANCE")
print(f"MAE:  £{mae:,.2f}")
print(f"RMSE: £{rmse:,.2f}")
print(f"MAPE: {mape:.2f}%")

print("\nCSV output:", CSV_OUTPUT)
print("Chart output:", HTML_OUTPUT)
print("\nForecast evaluation completed successfully!")
