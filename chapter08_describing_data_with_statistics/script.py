"""Chapter 8: Describing Data with Statistics -- code from the book, run top to bottom."""


# Where the Middle Is: Mean, Median and Mode
import pandas as pd

orders = pd.read_csv("orders_clean.csv")
completed = orders[orders["status"] == "completed"]
amount = completed["amount"]

print(round(amount.mean(), 2), amount.median())

amount.value_counts().head(3)

spend = completed.groupby("customer_id")["amount"].sum()
print(round(spend.mean(), 2), round(spend.median(), 2))
print(round((spend > spend.mean()).mean() * 100, 1))


# How Spread Out the Data Is
print(round(amount.max() - amount.min(), 2))

print(round(amount.var(), 2), round(amount.std(), 2))

products = pd.read_csv("products.csv")
with_category = completed.merge(products, on="product_id")
by_category = with_category.groupby("category")["amount"]
by_category.agg(["mean", "median", "std"]).round(2)


# Percentiles and Quartiles
amount.quantile([0.1, 0.25, 0.5, 0.75, 0.9, 0.99])


# The Shape of a Distribution
amount.plot(kind="hist", bins=25, title="Completed order amounts")

print(round(amount.skew(), 2), round(spend.skew(), 2))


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

# What Comes Next