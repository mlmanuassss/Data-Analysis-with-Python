"""Chapter 14: Reports, Excel and Dashboards -- the code from the book, run top to bottom."""


# Writing Results to Excel

import pandas as pd

orders = pd.read_csv("orders_clean.csv")
products = pd.read_csv("products.csv")
completed = orders[orders["status"] == "completed"]
sales = completed.merge(products, on="product_id")
sales["order_date"] = pd.to_datetime(sales["order_date"])

def weekly_report(start):
    start = pd.Timestamp(start)
    end = start + pd.Timedelta(days=6)
    week = sales[sales["order_date"].between(start, end)]
    summary = pd.Series({"Orders": len(week),
                         "Revenue": round(week["amount"].sum(), 2),
                         "Average order": round(week["amount"].mean(), 2),
                         "Customers": week["customer_id"].nunique()},
                        dtype=object)
    categories = week.groupby("category").agg(
        orders=("order_id", "count"), revenue=("amount", "sum"))
    categories = categories.sort_values("revenue", ascending=False)
    days = week.groupby(week["order_date"].dt.date).agg(
        orders=("order_id", "count"), revenue=("amount", "sum"))
    return summary, categories, days

summary, categories, days = weekly_report("2025-12-15")
summary

with pd.ExcelWriter("weekly_report.xlsx") as writer:
    summary.to_frame("value").to_excel(writer, sheet_name="Summary")
    categories.to_excel(writer, sheet_name="Categories")
    days.to_excel(writer, sheet_name="Days")

sheets = pd.ExcelFile("weekly_report.xlsx").sheet_names
print(sheets)  # ['Summary', 'Categories', 'Days']

pd.read_excel("weekly_report.xlsx", sheet_name="Categories")


# Formatting an Automated Excel Report

from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill

def tidy_sheet(sheet):
    for cell in sheet[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="2A7F8F")
    for column in sheet.columns:
        sheet.column_dimensions[column[0].column_letter].width = 16
    sheet.freeze_panes = "A2"

book = load_workbook("weekly_report.xlsx")
for sheet in book.worksheets:
    tidy_sheet(sheet)
for name in ["Categories", "Days"]:
    for cell in book[name]["C"][1:]:
        cell.number_format = "$#,##0.00"
book.save("weekly_report.xlsx")

for start in pd.date_range("2025-12-01", periods=4, freq="7D"):
    summary, categories, days = weekly_report(start)
    file = f"report_{start:%Y_%m_%d}.xlsx"
    with pd.ExcelWriter(file) as writer:
        summary.to_frame("value").to_excel(writer, sheet_name="Summary")
        categories.to_excel(writer, sheet_name="Categories")
        days.to_excel(writer, sheet_name="Days")


# Building a Dashboard with Streamlit

# In the notebook this cell writes dashboard.py with %%writefile.
open("dashboard.py", "w").write('import pandas as pd\nimport streamlit as st\n\nst.title("Harbour and Home sales")\norders = pd.read_csv("orders_clean.csv")\nproducts = pd.read_csv("products.csv")\ncompleted = orders[orders["status"] == "completed"]\nsales = completed.merge(products, on="product_id")\nsales["month"] = sales["order_date"].str[:7]\n\nchoices = ["All"] + sorted(sales["category"].unique())\ncategory = st.selectbox("Category", choices)\nif category != "All":\n    sales = sales[sales["category"] == category]\n\nleft, middle, right = st.columns(3)\nleft.metric("Revenue", f"${sales[\'amount\'].sum():,.0f}")\nmiddle.metric("Orders", f"{len(sales):,}")\nright.metric("Average order", f"${sales[\'amount\'].mean():.2f}")\nst.line_chart(sales.groupby("month")["amount"].sum())')


# Practice and Review

def monthly_report(month):
    period = sales["order_date"].dt.to_period("M")
    part = sales[period == month]
    summary = pd.Series({"Orders": len(part),
                         "Revenue": round(part["amount"].sum(), 2),
                         "Average order": round(part["amount"].mean(), 2),
                         "Customers": part["customer_id"].nunique()},
                        dtype=object)
    categories = part.groupby("category").agg(
        orders=("order_id", "count"), revenue=("amount", "sum"))
    categories = categories.sort_values("revenue", ascending=False)
    days = part.groupby(part["order_date"].dt.date).agg(
        orders=("order_id", "count"), revenue=("amount", "sum"))
    return summary, categories, days

summary, categories, days = monthly_report("2025-11")
summary

summary, categories, days = weekly_report("2025-12-15")
best = days["revenue"].idxmax()
row = days.index.get_loc(best) + 2
book = load_workbook("weekly_report.xlsx")
for cell in book["Days"][row]:
    cell.font = Font(bold=True)
book.save("weekly_report.xlsx")
print(best, row)  # 2025-12-16 3

# In the notebook this cell writes dashboard.py with %%writefile.
open("dashboard.py", "w").write('import pandas as pd\nimport streamlit as st\n\nst.title("Harbour and Home sales")\norders = pd.read_csv("orders_clean.csv")\nproducts = pd.read_csv("products.csv")\nstatuses = ["completed", "cancelled", "refunded"]\nstatus = st.selectbox("Status", statuses)\nchosen = orders[orders["status"] == status]\nsales = chosen.merge(products, on="product_id")\nsales["month"] = sales["order_date"].str[:7]\n\nchoices = ["All"] + sorted(sales["category"].unique())\ncategory = st.selectbox("Category", choices)\nif category != "All":\n    sales = sales[sales["category"] == category]\n\nleft, middle, right = st.columns(3)\nleft.metric("Revenue", f"${sales[\'amount\'].sum():,.0f}")\nmiddle.metric("Orders", f"{len(sales):,}")\nright.metric("Average order", f"${sales[\'amount\'].mean():.2f}")\nst.line_chart(sales.groupby("month")["amount"].sum())')
