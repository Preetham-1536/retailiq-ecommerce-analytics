
import pandas as pd
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

csv_file = BASE_DIR / "data" / "cleaned_data.csv"
db_file = BASE_DIR / "data" / "ecommerce.db"

print("Loading cleaned dataset...")

df = pd.read_csv(
    csv_file,
    dtype={"InvoiceNo": str, "StockCode": str}
)

conn = sqlite3.connect(db_file)

print("Creating SQL database...")

df.to_sql(
    "transactions",
    conn,
    if_exists="replace",
    index=False,
    chunksize=10000
)

conn.execute("""
CREATE INDEX IF NOT EXISTS idx_customer
ON transactions(CustomerID)
""")

conn.execute("""
CREATE INDEX IF NOT EXISTS idx_invoice
ON transactions(InvoiceNo)
""")

conn.execute("""
CREATE INDEX IF NOT EXISTS idx_country
ON transactions(Country)
""")

conn.execute("""
CREATE INDEX IF NOT EXISTS idx_month
ON transactions(YearMonth)
""")

conn.commit()

result = pd.read_sql_query("""
SELECT
    COUNT(*) AS TotalRecords,
    COUNT(DISTINCT CustomerID) AS TotalCustomers,
    COUNT(DISTINCT InvoiceNo) AS TotalOrders,
    ROUND(SUM(TotalSales), 2) AS TotalSales
FROM transactions
""", conn)

print("\nDATABASE SUMMARY")
print(result.to_string(index=False))

conn.close()

print("\nDatabase Created Successfully!")
print("Database Location:", db_file)
