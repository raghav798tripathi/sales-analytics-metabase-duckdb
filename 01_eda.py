"""Exploratory Data Analysis: data quality checks + two charts saved as PNG."""
import duckdb
import pandas as pd
import matplotlib
matplotlib.use("Agg")          # save charts as images, no pop-up window
import matplotlib.pyplot as plt
import seaborn as sns

con = duckdb.connect("sales.duckdb", read_only=True)
orders = con.execute("SELECT * FROM orders").df()
customers = con.execute("SELECT * FROM customers").df()
con.close()

# 1) First look at the data
print(orders.head())
orders.info()
print(orders.describe())

# 2) Data quality checks
print("\nMissing values:\n", orders.isnull().sum())
print("Duplicate rows:", orders.duplicated().sum())

# 3) Monthly revenue trend (completed orders only)
orders["order_date"] = pd.to_datetime(orders["order_date"])
done = orders[orders["status"] == "Completed"].copy()
done["month"] = done["order_date"].dt.to_period("M").astype(str)
monthly = done.groupby("month")["amount"].sum().reset_index()

plt.figure(figsize=(9, 4))
sns.lineplot(data=monthly, x="month", y="amount", marker="o")
plt.xticks(rotation=45)
plt.title("Monthly revenue")
plt.tight_layout()
plt.savefig("monthly_revenue.png")
plt.close()

# 4) Order amount by city
merged = done.merge(customers, on="customer_id")
plt.figure(figsize=(7, 4))
sns.boxplot(data=merged, x="city", y="amount")
plt.title("Order amount by city")
plt.tight_layout()
plt.savefig("amount_by_city.png")
plt.close()

print("\nSaved: monthly_revenue.png and amount_by_city.png")
