"""Chapter 3: Combining and Reshaping Data -- code from the book, run top to bottom."""


# Why Answers Live in More Than One Table

# Joining Tables with merge
import pandas as pd

orders = pd.read_csv("orders_clean.csv")
products = pd.read_csv("products.csv")
customers = pd.read_csv("customers.csv")

with_products = orders.merge(products, on="product_id")
with_products[["order_id", "product_id", "name", "category", "amount"]].head(3)

len(orders), len(with_products)

completed = with_products[with_products["status"] == "completed"]
completed.groupby("category")["amount"].sum().sort_values(ascending=False)

with_customers = orders.merge(customers, on="customer_id")
len(orders), len(with_customers)


# Choosing the Right Kind of Join
left = orders.merge(customers, on="customer_id", how="left", indicator=True)
left["_merge"].value_counts()

full = with_products.merge(customers, on="customer_id", how="left")
full["country"] = full["country"].fillna("Unknown")
done = full[full["status"] == "completed"]

by_country = done.groupby("country").agg(
    revenue=("amount", "sum"),
    orders=("order_id", "count"),
    customers=("customer_id", "nunique"),
)
by_country.sort_values("revenue", ascending=False).head(5)

messy = pd.concat([products, products[products["product_id"] == "P001"]])
len(orders.merge(messy, on="product_id"))

try:
    orders.merge(messy, on="product_id", validate="many_to_one")
except Exception as e:
    print(f"{type(e).__name__}: {e}")


# Stacking Tables with concat
orders_2024 = orders[orders["order_date"].str.startswith("2024")]
orders_2025 = orders[orders["order_date"].str.startswith("2025")]
len(orders_2024), len(orders_2025)

both_years = pd.concat([orders_2024, orders_2025], ignore_index=True)
len(both_years)

new_export = pd.DataFrame({
    "order_id": [113837, 113838], "customer_id": [1200, 3105],
    "product_id": ["P011", "P020"], "quantity": [2, 1],
    "amount": [25.98, 119.99], "order_date": ["2026-01-02", "2026-01-02"],
    "status": ["completed", "completed"], "coupon": ["WINTER10", None],
})
combined = pd.concat([orders, new_export], ignore_index=True)
combined[["order_id", "amount", "coupon"]].tail(3)


# Pivot Tables
completed = completed.assign(year=completed["order_date"].str[:4])

by_year = completed.pivot_table(index="category", columns="year",
                                values="amount", aggfunc="sum")
by_year

growth = (by_year["2025"] / by_year["2024"] - 1) * 100
growth.round(1).sort_values(ascending=False)


# Melt: From Wide to Long
wide = by_year.reset_index()
long = wide.melt(id_vars="category", var_name="year", value_name="revenue")
long.head(4)


# Crosstabs for Quick Counts
shares = pd.crosstab(with_products["category"], with_products["status"],
                     normalize="index")
(shares * 100).round(1)

visits = pd.read_csv("visits.csv")
visits["purchased"] = visits["furthest_step"] == "purchase"
rates = pd.crosstab(visits["device"], visits["purchased"], normalize="index")
(rates * 100).round(1)


# Practice and Review
pd.crosstab(customers["country"], customers["channel"])


# What Comes Next