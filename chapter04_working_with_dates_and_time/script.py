"""Chapter 4: Working with Dates and Time -- the code from the book, run top to bottom."""


# Turning Text into Real Dates

import pandas as pd

orders = pd.read_csv("orders_clean.csv")
products = pd.read_csv("products.csv")

orders["order_date"] = pd.to_datetime(orders["order_date"])
orders["order_date"].dtype

dates = orders["order_date"]
print(dates.max() - dates.min())  # 729 days 00:00:00

print(pd.to_datetime("05/04/2025"))  # 2025-05-04 00:00:00

day_first = pd.to_datetime("05/04/2025", format="%d/%m/%Y")
print(day_first)  # 2025-04-05 00:00:00

pd.to_datetime(pd.Series(["2025-01-30", "2025-02-30"]), errors="coerce")


# Pulling Out Parts of a Date

orders["year"] = dates.dt.year
orders["month"] = dates.dt.month
orders["weekday"] = dates.dt.day_name()
orders[["order_date", "year", "month", "weekday"]].head(3)

completed = orders[orders["status"] == "completed"]
by_day = completed.groupby("weekday")["amount"].sum()
by_day.sort_values(ascending=False).round(0)


# Resampling: Daily, Weekly and Monthly Views

sales = completed.set_index("order_date")["amount"]
daily = sales.resample("D").sum()
weekly = sales.resample("W").sum()
monthly = sales.resample("MS").sum()
print(len(daily), len(weekly), len(monthly))  # 730 105 24

monthly.plot(title="Monthly revenue")


# Rolling Averages

week_avg = daily.rolling(7).mean()
week_avg.tail(3).round(2)

with_category = completed.merge(products, on="product_id").set_index("order_date")
lighting = with_category[with_category["category"] == "Lighting"]["amount"]
lighting_monthly = lighting.resample("MS").sum()
lighting_trend = lighting_monthly.rolling(3).mean()

first_2024 = lighting_monthly["2024-01":"2024-06"].sum()
first_2025 = lighting_monthly["2025-01":"2025-06"].sum()
second_2024 = lighting_monthly["2024-07":"2024-12"].sum()
second_2025 = lighting_monthly["2025-07":"2025-12"].sum()

print(round((first_2025 / first_2024 - 1) * 100, 1))  # -12.3
print(round((second_2025 / second_2024 - 1) * 100, 1))  # 6.2


# Spotting Seasonality

months = monthly.groupby(monthly.index.month).mean()
season = months / months.mean()
season.round(2)


# A First Look at Forecasting

known = monthly[:"2025-06"]
actual = monthly["2025-07":]

recent_average = pd.Series(known.tail(3).mean(), index=actual.index)
same_month = pd.Series(monthly["2024-07":"2024-12"].values, index=actual.index)
growth = known["2025"].sum() / known["2024-01":"2024-06"].sum()
with_growth = same_month * growth
print(round(growth, 4))  # 1.0907

def average_error(forecast):
    return ((forecast - actual).abs() / actual).mean() * 100

for name, forecast in [("recent average", recent_average),
                       ("same month", same_month),
                       ("with growth", with_growth)]:
    print(name, round(average_error(forecast), 1))

growth_2025 = monthly["2025"].sum() / monthly["2024"].sum()
next_quarter = monthly["2025-01":"2025-03"] * growth_2025
next_quarter.index = next_quarter.index + pd.DateOffset(years=1)
next_quarter.round(0)


# Practice and Review

lighting_known = lighting_monthly[:"2025-06"]
lighting_actual = lighting_monthly["2025-07":]

deliveries = pd.to_datetime(pd.Series(["28/02/2026", "03/03/2026"]),
                            format="%d/%m/%Y")
print(deliveries[1] - deliveries[0])  # 3 days 00:00:00

quarterly = sales.resample("QS").sum()
quarterly.round(0)

windows = pd.DataFrame({"7 days": daily.rolling(7).mean(),
                        "90 days": daily.rolling(90).mean()})
windows.plot(title="Rolling averages of daily revenue")

months_ahead = lighting_actual.index
recent = pd.Series(lighting_known.tail(3).mean(), index=months_ahead)
same = pd.Series(lighting_monthly["2024-07":"2024-12"].values,
                 index=months_ahead)
light_growth = (lighting_known["2025"].sum()
                / lighting_known["2024-01":"2024-06"].sum())
grown = same * light_growth
print(round(light_growth, 4))  # 0.8771

def light_error(forecast):
    return ((forecast - lighting_actual).abs() / lighting_actual).mean() * 100

for name, forecast in [("recent average", recent), ("same month", same),
                       ("with growth", grown)]:
    print(name, round(light_error(forecast), 1))
