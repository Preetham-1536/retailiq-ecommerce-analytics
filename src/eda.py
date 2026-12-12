
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

print("Loading cleaned dataset...")

df = pd.read_csv(BASE_DIR / "data" / "cleaned_data.csv")

sns.set_theme(style="whitegrid")

# Key Performance Indicators
total_sales = df["TotalSales"].sum()
total_orders = df["InvoiceNo"].nunique()
total_customers = df["CustomerID"].nunique()

print("\nKEY PERFORMANCE INDICATORS")
print(f"Total Sales GBP: {total_sales:,.2f}")
print("Total Orders:", total_orders)
print("Total Customers:", total_customers)
print(f"Average Order Value: {total_sales / total_orders:.2f}")

# 1. Monthly Sales
monthly_sales = df.groupby("YearMonth")["TotalSales"].sum()

plt.figure(figsize=(12, 6))
monthly_sales.plot(kind="line", marker="o", color="#2563EB")
plt.title("Monthly Sales Trend")
plt.xlabel("Month")
plt.ylabel("Sales (GBP)")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "monthly_sales.png", dpi=150)
plt.close()

# 2. Top Products
top_products = df.groupby("Description")["TotalSales"].sum().nlargest(10)

plt.figure(figsize=(12, 7))
top_products.sort_values().plot(kind="barh", color="#10B981")
plt.title("Top 10 Products by Sales")
plt.xlabel("Sales (GBP)")
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "top_products.png", dpi=150)
plt.close()

# 3. Country Sales
country_sales = df.groupby("Country")["TotalSales"].sum().nlargest(10)

plt.figure(figsize=(11, 6))
country_sales.sort_values().plot(kind="barh", color="#6366F1")
plt.title("Top 10 Countries by Sales")
plt.xlabel("Sales (GBP)")
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "country_sales.png", dpi=150)
plt.close()

# 4. Daily Sales
days = ["Monday", "Tuesday", "Wednesday", "Thursday",
        "Friday", "Saturday", "Sunday"]

daily_sales = df.groupby("Day")["TotalSales"].sum().reindex(days, fill_value=0)

plt.figure(figsize=(10, 6))
daily_sales.plot(kind="bar", color="#F59E0B")
plt.title("Sales by Day of Week")
plt.ylabel("Sales (GBP)")
plt.xticks(rotation=30)
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "daily_sales.png", dpi=150)
plt.close()

# 5. Hourly Orders
hourly_orders = df.groupby("Hour")["InvoiceNo"].nunique()

plt.figure(figsize=(10, 6))
hourly_orders.plot(kind="bar", color="#0EA5E9")
plt.title("Orders by Hour")
plt.ylabel("Number of Orders")
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "hourly_orders.png", dpi=150)
plt.close()

# 6. Customer Behaviour
customer_orders = df.groupby("CustomerID")["InvoiceNo"].nunique()

repeat_customers = (customer_orders > 1).sum()
single_customers = (customer_orders == 1).sum()

plt.figure(figsize=(7, 7))
plt.pie(
    [repeat_customers, single_customers],
    labels=["Repeat Customers", "One-time Customers"],
    autopct="%1.1f%%",
    colors=["#2563EB", "#F59E0B"],
    startangle=90
)
plt.title("Customer Purchase Behaviour")
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "customer_behaviour.png", dpi=150)
plt.close()

# Business Insights
print("\nBUSINESS INSIGHTS")
print("Highest Sales Month:", monthly_sales.idxmax())
print("Top Product:", top_products.idxmax())
print("Top Country:", country_sales.idxmax())
print("Best Sales Day:", daily_sales.idxmax())
print("Peak Order Hour:", hourly_orders.idxmax())
print("Repeat Customers:", repeat_customers)
print("One-time Customers:", single_customers)
print(f"Repeat Customer Rate: {repeat_customers / total_customers * 100:.2f}%")

print("\n6 Charts Generated Successfully!")
print("EDA Completed Successfully!")
