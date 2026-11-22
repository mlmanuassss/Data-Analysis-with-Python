"""Chapter 15: A Complete Case Study -- code from the book, run top to bottom."""


# The Brief

# Planning the Analysis

# Checking and Preparing the Data
import pandas as pd
from scipy import stats

customers = pd.read_csv("customers.csv")
orders = pd.read_csv("orders_clean.csv")
completed = orders[orders["status"] == "completed"]

print(customers["customer_id"].is_unique)
print(customers["channel"].isna().sum())

unknown = ~completed["customer_id"].isin(customers["customer_id"])
print(unknown.sum(), completed.loc[unknown, "customer_id"].tolist())

per_customer = completed.groupby("customer_id").agg(
    orders=("order_id", "count"), spend=("amount", "sum"))
df = customers.merge(per_customer, on="customer_id", how="left")
df[["orders", "spend"]] = df[["orders", "spend"]].fillna(0)
print(len(df), (df["orders"] == 0).sum())

df["buyer"] = df["orders"] > 0
df["repeat"] = df["orders"] > 1
df["referred"] = df["channel"] == "Friend"
buyers = df[df["buyer"]]


# Exploring and Analysing
summary = df.groupby("channel").agg(signups=("customer_id", "size"),
                                    buyer_rate=("buyer", "mean"))
summary["repeat_rate"] = buyers.groupby("channel")["repeat"].mean()
summary["median_spend"] = buyers.groupby("channel")["spend"].median()
summary.round(3).sort_values("repeat_rate", ascending=False)


# Testing the Key Finding
buy = pd.crosstab(df["referred"], df["buyer"])
again = pd.crosstab(buyers["referred"], buyers["repeat"])
print(round(stats.chi2_contingency(buy).pvalue, 3))
print(round(stats.chi2_contingency(again).pvalue, 3))

referred = buyers[buyers["referred"]]["spend"]
others = buyers[~buyers["referred"]]["spend"]
print(referred.median(), others.median())
print(round(stats.mannwhitneyu(referred, others).pvalue, 4))


# The Recommendation

# Presenting Your Case Study in a Portfolio

# Practice and Review

# What Comes Next