
import sqlite3
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DB_FILE = BASE_DIR / "data" / "ecommerce.db"
OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

CSV_OUTPUT = OUTPUT_DIR / "forecast_model_comparison.csv"
HTML_OUTPUT = OUTPUT_DIR / "forecast_model_comparison.html"

print("RETAILIQ - FORECAST MODEL COMPARISON")

# 1. Load complete monthly sales data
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
    raise ValueError("Expected 12 complete monthly observations.")

# 2. Train-test split
train = df.iloc[:9].copy()
test = df.iloc[9:].copy()

y_train = train["ActualSales"].to_numpy()
y_test = test["ActualSales"].to_numpy()

# 3. Linear Regression forecast
X_train = np.arange(len(train))
X_test = np.arange(len(train), len(train) + len(test))

slope, intercept = np.polyfit(X_train, y_train, 1)

linear_predictions = (
    slope * X_test + intercept
)

linear_predictions = np.maximum(
    linear_predictions, 0
)

# 4. Recursive 3-month Moving Average forecast
history = list(y_train)
moving_predictions = []

for _ in range(len(test)):
    prediction = np.mean(history[-3:])
    moving_predictions.append(prediction)
    history.append(prediction)

moving_predictions = np.array(moving_predictions)

# 5. Evaluation function
def evaluate_model(actual, predicted):
    errors = actual - predicted

    return {
        "MAE": np.mean(np.abs(errors)),
        "RMSE": np.sqrt(np.mean(errors ** 2)),
        "MAPE": np.mean(
            np.abs(errors / actual)
        ) * 100
    }

linear_metrics = evaluate_model(
    y_test, linear_predictions
)

moving_metrics = evaluate_model(
    y_test, moving_predictions
)

# 6. Comparison table
comparison = pd.DataFrame([
    {
        "Model": "Linear Regression",
        **linear_metrics
    },
    {
        "Model": "3-Month Moving Average",
        **moving_metrics
    }
])

comparison[["MAE", "RMSE", "MAPE"]] = (
    comparison[["MAE", "RMSE", "MAPE"]].round(2)
)

print("\nMODEL PERFORMANCE COMPARISON")
print(comparison.to_string(index=False))

# 7. Actual vs predicted results
results = pd.DataFrame({
    "Month": test["YearMonth"].dt.strftime("%Y-%m"),
    "ActualSales": np.round(y_test, 2),
    "LinearRegression": np.round(
        linear_predictions, 2
    ),
    "MovingAverage": np.round(
        moving_predictions, 2
    )
})

results.to_csv(CSV_OUTPUT, index=False)

print("\nACTUAL VS PREDICTED SALES")
print(results.to_string(index=False))

# 8. Visual comparison
fig = go.Figure()

fig.add_trace(go.Scatter(
    x=test["YearMonth"],
    y=y_test,
    mode="lines+markers",
    name="Actual Sales"
))

fig.add_trace(go.Scatter(
    x=test["YearMonth"],
    y=linear_predictions,
    mode="lines+markers",
    name="Linear Regression"
))

fig.add_trace(go.Scatter(
    x=test["YearMonth"],
    y=moving_predictions,
    mode="lines+markers",
    name="3-Month Moving Average"
))

fig.update_layout(
    title="RetailIQ - Forecast Model Comparison",
    title_x=0.5,
    xaxis_title="Month",
    yaxis_title="Sales Revenue (£)",
    template="plotly_white",
    hovermode="x unified",
    height=600
)

fig.write_html(HTML_OUTPUT)

# 9. Identify lowest-error model
best_model = comparison.loc[
    comparison["MAPE"].idxmin(), "Model"
]

print("\nBEST MODEL BY TEST MAPE:", best_model)
print("\nCSV output:", CSV_OUTPUT)
print("Chart output:", HTML_OUTPUT)
print("\nModel comparison completed successfully!")
