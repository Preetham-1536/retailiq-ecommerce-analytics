
import pandas as pd
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DB_FILE = BASE_DIR / "data" / "ecommerce.db"
SQL_FILE = BASE_DIR / "sql" / "analysis.sql"
OUTPUT_DIR = BASE_DIR / "outputs" / "sql_results"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

query_names = [
    "business_kpis",
    "monthly_sales",
    "top_products",
    "top_countries",
    "high_value_customers",
    "monthly_growth",
    "repeat_customers",
    "customer_ranking",
    "cumulative_sales",
    "customer_classification"
]

print("E-COMMERCE SQL BUSINESS ANALYSIS")

# Read SQL file
sql_code = SQL_FILE.read_text(encoding="utf-8")

queries = [
    q.strip()
    for q in sql_code.split(";")
    if q.strip()
]

if len(queries) != 10:
    raise ValueError("Expected 10 SQL queries.")

# Connect to SQLite database
with sqlite3.connect(DB_FILE) as conn:

    for i, query in enumerate(queries):

        name = query_names[i]

        print("\n" + "=" * 50)
        print(f"QUERY {i + 1}: {name.upper()}")
        print("=" * 50)

        result = pd.read_sql_query(query, conn)

        print(result.to_string(index=False))

        result.to_csv(
            OUTPUT_DIR / f"{name}.csv",
            index=False
        )

print("\nAll 10 SQL Queries Executed Successfully!")
print("Results saved in:", OUTPUT_DIR)
print("SQL Analysis Completed Successfully!")
