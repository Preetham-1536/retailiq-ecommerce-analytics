
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

print("Loading dataset...")

df = pd.read_excel(BASE_DIR / "data" / "Online Retail.xlsx")

original_rows = len(df)

print("Original Records:", original_rows)

df = df.drop_duplicates()
df = df.dropna(subset=["CustomerID", "Description"])

df = df[~df["InvoiceNo"].astype(str).str.startswith("C")]
df = df[df["Quantity"] > 0]
df = df[df["UnitPrice"] > 0]

df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
df["CustomerID"] = df["CustomerID"].astype(int)
df["Description"] = df["Description"].str.strip()

df["TotalSales"] = df["Quantity"] * df["UnitPrice"]

df["Year"] = df["InvoiceDate"].dt.year
df["Month"] = df["InvoiceDate"].dt.month_name()
df["MonthNumber"] = df["InvoiceDate"].dt.month
df["YearMonth"] = df["InvoiceDate"].dt.strftime("%Y-%m")
df["Day"] = df["InvoiceDate"].dt.day_name()
df["Hour"] = df["InvoiceDate"].dt.hour

df.to_csv(BASE_DIR / "data" / "cleaned_data.csv", index=False)

print("\nDATA CLEANING SUMMARY")
print("Original Records:", original_rows)
print("Cleaned Records:", len(df))
print("Removed Records:", original_rows - len(df))
print("Total Customers:", df["CustomerID"].nunique())
print("Total Orders:", df["InvoiceNo"].nunique())
print("Total Countries:", df["Country"].nunique())
print("Total Sales GBP:", round(df["TotalSales"].sum(), 2))

print("\nData Cleaning Completed Successfully!")
