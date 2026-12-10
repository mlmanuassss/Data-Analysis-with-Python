"""Chapter 3: Combining and Reshaping Data -- the code from the book, run top to bottom."""


# Joining Tables with merge

import pandas as pd

orders = pd.read_csv("orders_clean.csv")
products = pd.read_csv("products.csv")
customers = pd.read_csv("customers.csv")

with_products = orders.merge(products, on="product_id")
with_products[["order_id", "product_id", "name", "category", "amount"]].head(3)

print(len(orders), len(with_products))  # 13836 13836

completed = with_products[with_products["status"] == "completed"]
completed.groupby("category")["amount"].sum().sort_values(ascending=False)

with_customers = orders.merge(customers, on="customer_id")
print(len(orders), len(with_customers))  # 13836 13832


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
print(len(orders.merge(messy, on="product_id")))  # 14898

try:
    orders.merge(messy, on="product_id", validate="many_to_one")
except Exception as error:  # this cell fails on purpose
    print(type(error).__name__ + ":", error)


# Stacking Tables with concat

orders_2024 = orders[orders["order_date"].str.startswith("2024")]
orders_2025 = orders[orders["order_date"].str.startswith("2025")]
print(len(orders_2024), len(orders_2025))  # 6595 7241

both_years = pd.concat([orders_2024, orders_2025], ignore_index=True)
print(len(both_years))  # 13836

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

visits_c = visits.merge(customers, on="customer_id", how="left")
print(len(visits_c))  # 69360
print(visits_c["country"].isna().sum())  # 35270
print(visits["customer_id"].isna().sum())  # 34588

counts = completed.pivot_table(index="category", columns="year",
                               values="order_id", aggfunc="count")
counts

by_channel = pd.crosstab(customers["country"], customers["channel"],
                         normalize="index")
(by_channel * 100).round(1)
