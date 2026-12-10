"""Chapter 8: Describing Data with Statistics -- the code from the book, run top to bottom."""


# Where the Middle Is: Mean, Median and Mode

import pandas as pd

orders = pd.read_csv("orders_clean.csv")
completed = orders[orders["status"] == "completed"]
amount = completed["amount"]

print(round(amount.mean(), 2), amount.median())  # 61.16 45.98

amount.value_counts().head(3)

spend = completed.groupby("customer_id")["amount"].sum()
print(round(spend.mean(), 2), round(spend.median(), 2))  # 333.97 194.96
print(round((spend > spend.mean()).mean() * 100, 1))  # 32.8


# How Spread Out the Data Is

print(round(amount.max() - amount.min(), 2))  # 766.41

print(round(amount.var(), 2), round(amount.std(), 2))  # 1896.93 43.55

products = pd.read_csv("products.csv")
with_category = completed.merge(products, on="product_id")
by_category = with_category.groupby("category")["amount"]
by_category.agg(["mean", "median", "std"]).round(2)


# Percentiles and Quartiles

amount.quantile([0.1, 0.25, 0.5, 0.75, 0.9, 0.99])


# The Shape of a Distribution

amount.plot(kind="hist", bins=25, title="Completed order amounts")

print(round(amount.skew(), 2), round(spend.skew(), 2))  # 2.47 2.82


# The Normal Distribution and Its Rules

daily = completed.groupby("order_date").size()
steady = daily.loc["2025-02-01":"2025-09-30"]
print(len(steady), round(steady.mean(), 2), round(steady.std(), 2))

m, s = steady.mean(), steady.std()
for k in [1, 2, 3]:
    share = ((steady - m).abs() <= k * s).mean() * 100
    print(k, round(share, 1))


# Describing a Whole Dataset at Once

amount.describe().round(2)

orders["status"].describe()


# Practice and Review

per_customer = completed.groupby("customer_id").size()
print(round(per_customer.mean(), 2), per_customer.median())  # 5.46 3.0

by_category.quantile([0.5, 0.9]).unstack().round(2)

products["price"].plot(kind="hist", bins=10, title="Product prices")

print(round(products["price"].mean(), 2), products["price"].median())  # 43.35 34.99

busy = daily.loc["2025-11-01":"2025-12-31"]
m, s = busy.mean(), busy.std()
print(len(busy), round(m, 2), round(s, 2))  # 61 29.84 5.95
print((busy >= 29).sum())  # 35

for k in [1, 2, 3]:
    share = ((busy - m).abs() <= k * s).mean() * 100
    print(k, round(share, 1))
