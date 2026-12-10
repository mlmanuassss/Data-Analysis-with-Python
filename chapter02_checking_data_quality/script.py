"""Chapter 2: Checking Data Quality -- the code from the book, run top to bottom."""


# Profiling a Dataset

import pandas as pd

customers = pd.read_csv("customers.csv")
products = pd.read_csv("products.csv")
orders = pd.read_csv("orders.csv")

print(orders.shape)  # (13866, 7)

orders.dtypes

orders["amount"].describe().round(2)

orders["status"].value_counts()

customers.isna().sum()

orders.nunique()


# Writing Validation Rules

print(orders.duplicated().sum())  # 30

bad_amount = orders["amount"] <= 0
orders.loc[bad_amount, ["order_id", "product_id", "amount", "order_date"]]

bad_date = ~orders["order_date"].between("2024-01-01", "2025-12-31")
orders.loc[bad_date, ["order_id", "amount", "order_date"]]

unknown = ~orders["customer_id"].isin(customers["customer_id"])
orders.loc[unknown, ["order_id", "customer_id", "amount"]]


# Checking Totals Against a Trusted Source

finance = pd.read_csv("finance_monthly.csv")
finance.head(3)

completed = orders[orders["status"] == "completed"]
ours = completed.groupby(completed["order_date"].str[:7])["amount"].sum()

theirs = finance.set_index("month")["revenue"]
gap = (ours - theirs).round(2)
print(gap["2025-01"])  # -34.0

print((gap != 0).sum())  # 19

gap.abs().sort_values(ascending=False).head(3)


# Finding Outliers

q1, q3 = orders["amount"].quantile([0.25, 0.75])
iqr = q3 - q1
low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr
print(q1, q3, iqr)  # 34.99 79.98 44.99
print(low, high)  # -32.495 147.465

outside = (orders["amount"] < low) | (orders["amount"] > high)
print(outside.sum())  # 725

amount = orders["amount"]
z = (amount - amount.mean()) / amount.std()
print((z.abs() > 3).sum())  # 21

cols = ["order_id", "product_id", "quantity", "amount", "z"]
orders.assign(z=z.round(1)).sort_values("z", ascending=False)[cols].head(3)

prices = products.set_index("product_id")["price"]
expected = (orders["product_id"].map(prices) * orders["quantity"]).round(2)
wrong = orders["amount"].abs() != expected
result = orders.loc[wrong, ["order_id", "product_id", "quantity", "amount"]]
result.assign(expected=expected[wrong])


# Making Your Checks Reusable

def check_orders(orders, customers):
    dates = orders["order_date"]
    statuses = ["completed", "cancelled", "refunded"]
    checks = {
        "duplicate rows": orders.duplicated().sum(),
        "amount zero or below": (orders["amount"] <= 0).sum(),
        "date outside 2024 to 2025": (~dates.between("2024-01-01", "2025-12-31")).sum(),
        "unknown customer": (~orders["customer_id"].isin(customers["customer_id"])).sum(),
        "unknown status": (~orders["status"].isin(statuses)).sum(),
    }
    return pd.Series(checks, name="problems")

check_orders(orders, customers)

clean = orders.drop_duplicates().copy()
clean["amount"] = clean["amount"].abs()

expected = (clean["product_id"].map(prices) * clean["quantity"]).round(2)
wrong = clean["amount"] != expected
clean.loc[wrong, "amount"] = expected[wrong]

real_dates = {101825: "2024-05-05", 107017: "2025-01-30"}
moved = clean["order_id"].isin(real_dates.keys())
clean.loc[moved, "order_date"] = clean.loc[moved, "order_id"].map(real_dates)
check_orders(clean, customers)

done = clean[clean["status"] == "completed"]
ours = done.groupby(done["order_date"].str[:7])["amount"].sum()
gap = (ours - theirs).round(2)
print((gap != 0).sum())  # 0


# Practice and Review

q1, q3 = orders["quantity"].quantile([0.25, 0.75])

customers.nunique()

visits = pd.read_csv("visits.csv")
steps = ["home", "product", "cart", "checkout", "purchase"]
bad_step = ~visits["furthest_step"].isin(steps)
bad_date = ~visits["visit_date"].between("2024-01-01", "2025-12-31")
print(bad_step.sum(), bad_date.sum())  # 0 0

iqr = q3 - q1
high = q3 + 1.5 * iqr
print(q1, q3, iqr, high)  # 1.0 2.0 1.0 3.5
print((orders["quantity"] > high).sum())  # 1
