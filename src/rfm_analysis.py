
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_FILE = BASE_DIR / "data" / "cleaned_data.csv"
OUTPUT_DIR = BASE_DIR / "outputs"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print("Loading cleaned dataset...")

df = pd.read_csv(DATA_FILE)

df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])

# Reference date for historical dataset
snapshot_date = df["InvoiceDate"].max().normalize() + pd.Timedelta(days=1)

# Calculate RFM metrics
rfm = df.groupby("CustomerID").agg(
    Recency=("InvoiceDate", lambda x: (
        snapshot_date - x.max().normalize()
    ).days),
    Frequency=("InvoiceNo", "nunique"),
    Monetary=("TotalSales", "sum")
).reset_index()

rfm["Monetary"] = rfm["Monetary"].round(2)

# Calculate RFM scores from 1 to 5
rfm["R_Score"] = pd.cut(
    rfm["Recency"].rank(pct=True),
    bins=[0, 0.2, 0.4, 0.6, 0.8, 1],
    labels=[5, 4, 3, 2, 1],
    include_lowest=True
).astype(int)

rfm["F_Score"] = pd.cut(
    rfm["Frequency"].rank(pct=True),
    bins=[0, 0.2, 0.4, 0.6, 0.8, 1],
    labels=[1, 2, 3, 4, 5],
    include_lowest=True
).astype(int)

rfm["M_Score"] = pd.cut(
    rfm["Monetary"].rank(pct=True),
    bins=[0, 0.2, 0.4, 0.6, 0.8, 1],
    labels=[1, 2, 3, 4, 5],
    include_lowest=True
).astype(int)

# Combined RFM score
rfm["RFM_Score"] = (
    rfm["R_Score"].astype(str)
    + rfm["F_Score"].astype(str)
    + rfm["M_Score"].astype(str)
)

# Customer segmentation
def segment_customer(row):

    r = row["R_Score"]
    f = row["F_Score"]
    m = row["M_Score"]

    if r >= 4 and f >= 4 and m >= 4:
        return "Champions"

    elif r >= 3 and f >= 4:
        return "Loyal Customers"

    elif r >= 4 and row["Frequency"] == 1:
        return "New Customers"

    elif r >= 4 and f >= 2:
        return "Potential Loyalists"

    elif r <= 2 and (f >= 3 or m >= 4):
        return "At Risk"

    elif r <= 2:
        return "Hibernating"

    else:
        return "Regular Customers"


rfm["Segment"] = rfm.apply(
    segment_customer, axis=1
)

# Segment summary
summary = rfm.groupby("Segment").agg(
    Customers=("CustomerID", "count"),
    AverageRecency=("Recency", "mean"),
    AverageFrequency=("Frequency", "mean"),
    TotalSales=("Monetary", "sum"),
    AverageCustomerValue=("Monetary", "mean")
).round(2).reset_index()

summary["CustomerPercentage"] = (
    summary["Customers"] / len(rfm) * 100
).round(2)

summary["SalesPercentage"] = (
    summary["TotalSales"] /
    summary["TotalSales"].sum() * 100
).round(2)

summary = summary.sort_values(
    "TotalSales", ascending=False
)

# Save results
rfm.to_csv(
    OUTPUT_DIR / "rfm_customers.csv",
    index=False
)

summary.to_csv(
    OUTPUT_DIR / "rfm_summary.csv",
    index=False
)

print("\nRFM CUSTOMER SEGMENTATION")
print("Snapshot Date:", snapshot_date.date())
print("Total Customers:", len(rfm))

print("\nCUSTOMER SEGMENT SUMMARY")
print(summary.to_string(index=False))

# Chart 1: Customer segments
sns.set_theme(style="whitegrid")

plt.figure(figsize=(12, 6))

sns.barplot(
    data=summary.sort_values(
        "Customers", ascending=False
    ),
    x="Customers",
    y="Segment",
    color="steelblue"
)

plt.title("RFM Customer Segmentation")
plt.xlabel("Number of Customers")
plt.ylabel("Customer Segment")
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "rfm_customer_segments.png",
    dpi=300
)

plt.close()

# Chart 2: Revenue by segment
plt.figure(figsize=(12, 6))

sns.barplot(
    data=summary,
    x="TotalSales",
    y="Segment",
    color="seagreen"
)

plt.title("Sales by Customer Segment")
plt.xlabel("Total Sales (GBP)")
plt.ylabel("Customer Segment")
plt.ticklabel_format(
    style="plain", axis="x"
)
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "rfm_segment_sales.png",
    dpi=300
)

plt.close()

print("\n2 RFM Charts Generated Successfully!")
print("RFM Customer Segmentation Completed Successfully!")
