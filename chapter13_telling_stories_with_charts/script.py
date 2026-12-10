"""Chapter 13: Telling Stories with Charts -- the code from the book, run top to bottom."""


# Better Charts with seaborn

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid")

orders = pd.read_csv("orders_clean.csv")
completed = orders[orders["status"] == "completed"]
products = pd.read_csv("products.csv")
sales = completed.merge(products, on="product_id")
by_category = (sales.groupby("category")["amount"]
               .sum().sort_values(ascending=False)
               .reset_index())
by_category

ax = sns.barplot(data=by_category, x="amount", y="category",
                 color="steelblue")
ax.set(xlabel="Revenue in dollars", ylabel="")
plt.show()

order = by_category["category"]
sns.boxplot(data=sales, x="amount", y="category", order=order,
            color="lightblue")
plt.xlim(0, 260)
plt.show()


# Titles and Annotations That Explain

finance = pd.read_csv("finance_monthly.csv")
finance["year"] = finance["month"].str[:4]
finance["month_number"] = finance["month"].str[5:].astype(int)

fig, ax = plt.subplots(figsize=(9, 4))
sns.lineplot(data=finance, x="month_number", y="revenue", hue="year",
             marker="o", ax=ax)
ax.set_title("December brings in about 1.7 times an average month",
             loc="left", fontweight="bold")
ax.set(xlabel="Month", ylabel="Revenue in dollars", xticks=range(1, 13))
ax.annotate("$58,915 in December 2025", xy=(12, 58915),
            xytext=(7.6, 56000), arrowprops={"arrowstyle": "->"})
sns.despine()
fig.savefig("revenue_by_month.png", dpi=200, bbox_inches="tight")


# Small Multiples

sales["month"] = pd.to_datetime(sales["order_date"].str[:7])
monthly = (sales.groupby(["category", "month"], as_index=False)["amount"]
           .sum())

grid = sns.relplot(data=monthly, x="month", y="amount", col="category",
                   col_wrap=3, kind="line", height=2.4, aspect=1.4)
grid.set_titles("{col_name}")
grid.set_axis_labels("", "Revenue in dollars")
plt.show()


# Interactive Charts with Plotly

import plotly.express as px

fig = px.line(finance, x="month_number", y="revenue", color="year",
              markers=True, title="Monthly revenue, 2024 and 2025")
fig.update_layout(xaxis_title="Month", yaxis_title="Revenue in dollars")
fig.write_html("revenue.html")


# Practice and Review

counts = sales["category"].value_counts().reset_index()
ax = sns.barplot(data=counts, x="count", y="category", color="steelblue")
ax.set(xlabel="Completed orders", ylabel="")
ax.set_title("Kitchen gets four times as many orders as Bedding",
             loc="left", fontweight="bold")
plt.show()

print(counts["count"].iloc[0], counts["count"].iloc[-1])  # 4312 1041

colours = {c: "lightsteelblue" for c in by_category["category"]}
colours["Lighting"] = "crimson"
ax = sns.barplot(data=by_category, x="amount", y="category",
                 hue="category", palette=colours, legend=False)
ax.set_title("Lighting is the third biggest category", loc="left",
             fontweight="bold")
plt.show()

orders["month"] = pd.to_datetime(orders["order_date"].str[:7])
by_status = orders.groupby(["status", "month"]).size()
by_status = by_status.reset_index(name="orders")
grid = sns.relplot(data=by_status, x="month", y="orders", col="status",
                   kind="line", height=2.6, aspect=1.2,
                   facet_kws={"sharey": False})
grid.set_titles("{col_name}")
plt.show()

shares = orders["status"].value_counts(normalize=True) * 100
print(shares.round(1).to_dict())

units = sales.groupby(["name", "price"], as_index=False)["quantity"].sum()
title = "Price tells you little about how much a product sells"
fig = px.scatter(units, x="price", y="quantity", hover_name="name",
                 title=title)
fig.write_html("price_vs_units.html")

print(units["price"].corr(units["quantity"]).round(2))  # -0.13
