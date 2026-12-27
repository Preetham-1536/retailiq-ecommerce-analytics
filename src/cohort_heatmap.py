
import pandas as pd
import plotly.express as px
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "outputs" / "sql_results" / "cohort_retention.csv"
OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = OUTPUT_DIR / "cohort_retention_heatmap.html"

print("RETAILIQ - COHORT RETENTION HEATMAP")

# Load cohort results
df = pd.read_csv(INPUT_FILE)

if df.empty:
    raise ValueError("Cohort retention data is empty.")

# Convert long-format data into heatmap format
heatmap_data = df.pivot(
    index="CohortMonth",
    columns="CohortIndex",
    values="RetentionPercentage"
)

# Create interactive heatmap
fig = px.imshow(
    heatmap_data,
    text_auto=".1f",
    aspect="auto",
    color_continuous_scale="Blues",
    labels={
        "x": "Months Since First Purchase",
        "y": "Customer Cohort",
        "color": "Retention (%)"
    },
    title="RetailIQ - Customer Cohort Retention Analysis"
)

fig.update_layout(
    template="plotly_white",
    title_x=0.5,
    xaxis_title="Months Since First Purchase",
    yaxis_title="Customer Cohort Month",
    height=650
)

fig.update_traces(
    hovertemplate=(
        "Cohort: %{y}<br>"
        "Month Index: %{x}<br>"
        "Retention: %{z:.2f}%"
        "<extra></extra>"
    )
)

# Save interactive chart
fig.write_html(OUTPUT_FILE)

print("\nHeatmap created successfully!")
print("Output:", OUTPUT_FILE)
print("Cohorts:", len(heatmap_data))
print("Maximum cohort age:", int(df["CohortIndex"].max()))

