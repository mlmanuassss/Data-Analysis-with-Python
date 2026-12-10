"""Chapter 12: Funnels, Cohorts and Segments -- the code from the book, run top to bottom."""


# Building a Funnel from Website Visits

import pandas as pd

visits = pd.read_csv("visits.csv")
steps = ["home", "product", "cart", "checkout", "purchase"]
position = {step: i for i, step in enumerate(steps)}
visits["reached"] = visits["furthest_step"].map(position)

funnel = pd.Series({s: (visits["reached"] >= i).sum()
                    for i, s in enumerate(steps)})

funnel

table = pd.DataFrame({"visits": funnel,
                      "overall": (funnel / funnel["home"] * 100).round(1),
                      "step": (funnel / funnel.shift() * 100).round(1)})
table

def step_rates(group):
    counts = pd.Series({s: (group["reached"] >= i).sum()
                        for i, s in enumerate(steps)})
    return (counts / counts.shift() * 100).round(1)

visits.groupby("device").apply(step_rates).drop(columns="home")


# Cohorts: Do Customers Come Back

orders = pd.read_csv("orders_clean.csv")
completed = orders[orders["status"] == "completed"].copy()
completed["quarter"] = pd.to_datetime(completed["order_date"]).dt.to_period("Q")
first = completed.groupby("customer_id")["quarter"].transform("min")
completed["cohort"] = first

gap = completed["quarter"] - completed["cohort"]
completed["quarters_later"] = gap.apply(lambda x: x.n)


# Reading a Retention Table

active = completed.groupby(["cohort", "quarters_later"])["customer_id"].nunique()
active = active.unstack()
retention = active.div(active[0], axis=0) * 100
retention.round(1)


# Segments: Not All Customers Are Alike

per_customer = completed.groupby("customer_id").agg(
    orders=("order_id", "count"), spend=("amount", "sum"))
bands = [0, 1, 4, 1000]
names = ["one order", "2 to 4 orders", "5 or more"]
per_customer["group"] = pd.cut(per_customer["orders"], bands, labels=names)

summary = per_customer.groupby("group", observed=True).agg(
    customers=("spend", "size"), revenue=("spend", "sum"))
summary["share"] = (summary["revenue"] / summary["revenue"].sum() * 100).round(1)
summary


# RFM Segmentation

completed["order_date"] = pd.to_datetime(completed["order_date"])
today = pd.Timestamp("2026-01-01")
rfm = completed.groupby("customer_id").agg(
    last=("order_date", "max"), frequency=("order_id", "count"),
    monetary=("amount", "sum"))
rfm["recency"] = (today - rfm["last"]).dt.days

rfm["R"] = pd.qcut(rfm["recency"], 4, labels=[4, 3, 2, 1]).astype(int)
ranked = rfm["frequency"].rank(method="first")
rfm["F"] = pd.qcut(ranked, 4, labels=[1, 2, 3, 4]).astype(int)
rfm["M"] = pd.qcut(rfm["monetary"], 4, labels=[1, 2, 3, 4]).astype(int)
rfm[["recency", "frequency", "monetary", "R", "F", "M"]].head(3)

def segment(row):
    if row["R"] >= 3 and row["F"] >= 3:
        return "champions"
    if row["F"] >= 3:
        return "at risk"
    if row["R"] >= 3:
        return "new or occasional"
    return "lapsed"

rfm["segment"] = rfm.apply(segment, axis=1)

rfm.groupby("segment").agg(
    customers=("monetary", "size"), days_since=("recency", "mean"),
    orders=("frequency", "mean"), revenue=("monetary", "sum")).round(0)


# Practice and Review

visits["month"] = pd.to_datetime(visits["visit_date"]).dt.to_period("M")
bought = visits["reached"] == 4
monthly = (bought.groupby(visits["month"]).mean() * 100).round(1)
monthly.plot(marker="o", title="Visits that end in a purchase (%)")

print(monthly["2024-12"], monthly["2025-12"])  # 8.8 8.7
print(monthly.idxmax(), monthly.max())  # 2024-09 10.1
print(monthly.idxmin(), monthly.min())  # 2025-01 7.6

completed["month"] = completed["order_date"].dt.to_period("M")
by_customer = completed.groupby("customer_id")["month"]
completed["first_month"] = by_customer.transform("min")
gap = completed["month"] - completed["first_month"]
completed["months_later"] = gap.apply(lambda x: x.n)
groups = completed.groupby(["first_month", "months_later"])
m_active = groups["customer_id"].nunique().unstack()
m_retention = m_active.div(m_active[0], axis=0) * 100

print(int(m_active[0].min()), int(m_active[0].max()))  # 61 144
one_month = m_retention[1].round(1)
print(one_month.min(), one_month.max())  # 9.3 70.6

rfm["per_order"] = rfm["monetary"] / rfm["frequency"]
per_order = rfm.groupby("segment")["per_order"].mean().round(2)
per_order.sort_values(ascending=False)

pd.crosstab(rfm["segment"], rfm["M"])
