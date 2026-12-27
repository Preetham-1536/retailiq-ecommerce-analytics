import sqlite3
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DB_FILE = BASE_DIR / "data" / "ecommerce.db"
SQL_FILE = BASE_DIR / "sql" / "customer_lifetime_value.sql"
OUTPUT_DIR = BASE_DIR / "outputs" / "sql_results"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = OUTPUT_DIR / "customer_lifetime_value.csv"

print("RETAILIQ - CUSTOMER LIFETIME VALUE ANALYSIS")

sql_query = SQL_FILE.read_text(encoding="utf-8")

with sqlite3.connect(DB_FILE) as conn:
    df = pd.read_sql_query(sql_query, conn)

if df.empty:
    raise ValueError("CLV analysis returned no records.")

if df["CustomerID"].duplicated().any():
    raise ValueError("Duplicate customers detected.")

if (df["LifetimeRevenue"] <= 0).any():
    raise ValueError("Invalid customer lifetime revenue detected.")

df.to_csv(OUTPUT_FILE, index=False)

print("\nCLV ANALYSIS SUMMARY")
print("Total customers:", len(df))
print("Total lifetime revenue:", round(df["LifetimeRevenue"].sum(), 2))
print("Average customer lifetime revenue:", round(df["LifetimeRevenue"].mean(), 2))

print("\nTOP 10 HIGH-VALUE CUSTOMERS")
print(df.head(10).to_string(index=False))

print("\nCLV analysis completed successfully!")
print("Output saved:", OUTPUT_FILE)