
import sqlite3
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DB_FILE = BASE_DIR / "data" / "ecommerce.db"
SQL_FILE = BASE_DIR / "sql" / "cohort_analysis.sql"
OUTPUT_DIR = BASE_DIR / "outputs" / "sql_results"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print("RETAILIQ - COHORT RETENTION ANALYSIS")

# Read SQL query
sql_query = SQL_FILE.read_text(encoding="utf-8")

# Execute query
with sqlite3.connect(DB_FILE) as conn:
    result = pd.read_sql_query(sql_query, conn)

# Display results
print("\nCOHORT RETENTION RESULTS")
print(result.to_string(index=False))

# Save results
output_file = OUTPUT_DIR / "cohort_retention.csv"
result.to_csv(output_file, index=False)

# Validate results
if result.empty:
    raise ValueError("Cohort analysis returned no records.")

if not result["RetentionPercentage"].between(0, 100).all():
    raise ValueError("Invalid retention percentage detected.")

print("\nCohort analysis completed successfully!")
print("Total cohort records:", len(result))
print("Output saved:", output_file)
