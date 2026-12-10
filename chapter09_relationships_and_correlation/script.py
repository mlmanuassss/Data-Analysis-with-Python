"""Chapter 9: Relationships and Correlation -- the code from the book, run top to bottom."""


# Seeing a Relationship in a Scatter Plot

import pandas as pd

orders = pd.read_csv("orders_clean.csv")
completed = orders[orders["status"] == "completed"]
visits = pd.read_csv("visits.csv")
finance = pd.read_csv("finance_monthly.csv")

visits["month"] = visits["visit_date"].str[:7]
monthly = visits.groupby("month").size().to_frame("visits")
monthly["revenue"] = finance.set_index("month")["revenue"]
monthly.head(3)

monthly.plot(kind="scatter", x="visits", y="revenue")

products = pd.read_csv("products.csv").set_index("product_id")
products["units"] = completed.groupby("product_id")["quantity"].sum()
products.plot(kind="scatter", x="price", y="units")


# Measuring Correlation

print(round(monthly["visits"].corr(monthly["revenue"]), 2))  # 0.98
print(round(products["price"].corr(products["units"]), 2))  # -0.13

per_customer = completed.groupby("customer_id")["amount"].agg(["count", "sum", "mean"])
per_customer.columns = ["orders", "spend", "avg_order"]

s, a = per_customer["spend"], per_customer["avg_order"]
print(round(s.corr(a), 2))  # 0.18
print(round(s.corr(a, method="spearman"), 2))  # 0.49


# Relationships Between Categories

visits["bought"] = visits["furthest_step"] == "purchase"
visits.groupby("device")["bought"].mean().round(3)

steps = ["home", "product", "cart", "checkout", "purchase"]
table = pd.crosstab(visits["device"], visits["furthest_step"], normalize="index")
(table[steps] * 100).round(1)


# Correlation Is Not Causation

orders["month"] = orders["order_date"].str[:7]
cancelled = orders[orders["status"] == "cancelled"]
monthly["cancelled"] = cancelled.groupby("month").size()
print(round(monthly["cancelled"].corr(monthly["revenue"]), 2))  # 0.87


# Simpson's Paradox

deliveries = pd.read_csv("deliveries.csv")
on_time = deliveries.groupby("courier")["on_time"]
on_time.mean().round(3)

by_area = deliveries.groupby(["area", "courier"])["on_time"]
by_area.mean().round(3).unstack()

pd.crosstab(deliveries["area"], deliveries["courier"])


# A Correlation Matrix for the Whole Shop

customers = pd.read_csv("customers.csv").set_index("customer_id")
table = per_customer.join(customers, how="inner")
table["visits"] = visits["customer_id"].value_counts()
signed_up = pd.to_datetime(table["signup_date"])
table["days_member"] = (pd.Timestamp("2025-12-31") - signed_up).dt.days

cols = ["orders", "spend", "avg_order", "visits", "days_member"]
table[cols].corr().round(2)


# Practice and Review

per_customer.plot(kind="scatter", x="orders", y="spend")

o, t = per_customer["orders"], per_customer["spend"]
print(round(o.corr(t), 2), round(o.corr(t, method="spearman"), 2))  # 0.97 0.93

days = pd.DataFrame({
    "visits": visits.groupby("visit_date").size(),
    "orders": completed.groupby("order_date").size(),
})
print(len(days), round(days["visits"].corr(days["orders"]), 2))  # 731 0.69

with_both = completed.merge(customers, left_on="customer_id", right_index=True)
with_both = with_both.merge(products, left_on="product_id", right_index=True)
mix = pd.crosstab(with_both["country"], with_both["category"], normalize="index")
(mix * 100).round(1)

days_taken = deliveries.groupby("courier")["days_taken"]
days_taken.mean().round(2)

by_area = deliveries.groupby(["area", "courier"])["days_taken"]
by_area.mean().round(2).unstack()
