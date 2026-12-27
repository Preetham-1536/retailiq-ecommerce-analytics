import pandas as pd
import plotly.express as px
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    BASE_DIR / "outputs" / "sql_results"
    / "customer_lifetime_value.csv"
)

OUTPUT_FILE = BASE_DIR / "outputs" / "top_10_clv_customers.html"

df = pd.read_csv(INPUT_FILE)

if df.empty:
    raise ValueError("CLV dataset is empty.")

top10 = df.nlargest(10, "LifetimeRevenue").copy()

top10["CustomerID"] = top10["CustomerID"].astype(str)

fig = px.bar(
    top10.sort_values("LifetimeRevenue"),
    x="LifetimeRevenue",
    y="CustomerID",
    orientation="h",
    text="LifetimeRevenue",
    color="LifetimeRevenue",
    color_continuous_scale="Blues",
    title="RetailIQ - Top 10 High-Value Customers",
    labels={
        "LifetimeRevenue": "Lifetime Revenue (£)",
        "CustomerID": "Customer ID"
    }
)

fig.update_traces(
    texttemplate="£%{text:,.0f}",
    textposition="outside",
    hovertemplate=(
        "Customer ID: %{y}<br>"
        "Lifetime Revenue: £%{x:,.2f}"
        "<extra></extra>"
    )
)

fig.update_layout(
    template="plotly_white",
    title_x=0.5,
    height=600,
    showlegend=False
)

fig.write_html(OUTPUT_FILE)

print("CLV visualization created successfully!")
print("Output:", OUTPUT_FILE)
print("Customers displayed:", len(top10))