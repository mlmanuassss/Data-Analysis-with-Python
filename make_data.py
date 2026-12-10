"""Build the Harbour and Home dataset used in every chapter of
Data Analysis with Python (ML Manuals, Book 3).

Run once: python make_data.py
The fixed seed means everyone gets exactly the same files, so every
number printed in the book can be reproduced in a notebook.

The raw files deliberately contain a few problems (duplicates, impossible
values, orphan ids, a typo outlier, missing countries) that Chapter 2
teaches the reader to find.
"""
import numpy as np
import pandas as pd

rng = np.random.default_rng(2026)
START, END = pd.Timestamp("2024-01-01"), pd.Timestamp("2025-12-31")

# ---------------- products ----------------
catalog = {
    "Kitchen": [("Glass Kettle", 39.99), ("Bamboo Cutting Board", 24.99), ("Chef Knife", 54.99),
                ("Cast Iron Pan", 44.99), ("Spice Rack", 29.99), ("Pour Over Coffee Set", 34.99),
                ("Stoneware Mixing Bowls", 32.99), ("Salad Spinner", 19.99), ("Wooden Spoon Set", 14.99),
                ("Enamel Dutch Oven", 79.99)],
    "Dining": [("Ceramic Mug", 12.99), ("Linen Napkins Set", 22.99), ("Dinner Plate Set", 49.99),
               ("Glass Tumblers", 26.99), ("Serving Platter", 34.99), ("Cutlery Set", 59.99),
               ("Teapot", 36.99), ("Cotton Tablecloth", 39.99)],
    "Lighting": [("Table Lamp", 64.99), ("Floor Lamp", 119.99), ("String Lights", 21.99),
                 ("Pendant Shade", 74.99), ("Reading Light", 44.99), ("Candle Lantern", 27.99)],
    "Bedding": [("Cotton Duvet Cover", 69.99), ("Linen Pillowcases", 29.99), ("Wool Throw", 84.99),
                ("Feather Pillow", 39.99), ("Fitted Sheet", 34.99), ("Weighted Blanket", 99.99)],
    "Decor": [("Ceramic Vase", 29.99), ("Wall Mirror", 89.99), ("Picture Frame Set", 34.99),
              ("Woven Basket", 24.99), ("Scented Candle", 18.99), ("Indoor Plant Pot", 22.99),
              ("Wall Clock", 42.99)],
    "Storage": [("Glass Food Jars", 27.99), ("Shoe Rack", 49.99), ("Under Bed Box", 24.99),
                ("Bathroom Shelf", 39.99), ("Laundry Hamper", 34.99)],
}
rows, pid = [], 1
for cat, items in catalog.items():
    for name, price in items:
        launched = START - pd.Timedelta(days=int(rng.integers(30, 900)))
        rows.append((f"P{pid:03d}", name, cat, price, launched.date()))
        pid += 1
products = pd.DataFrame(rows, columns=["product_id", "name", "category", "price", "launch_date"])
popularity = rng.gamma(2.0, 1.0, len(products))
popularity[products["name"].isin(["Ceramic Mug", "Glass Kettle", "Scented Candle", "String Lights"])] *= 3
popularity /= popularity.sum()

# ---------------- customers ----------------
countries = ["United States", "United Kingdom", "Germany", "India", "Canada",
             "Australia", "France", "Netherlands", "Japan", "Brazil"]
cweights = np.array([0.30, 0.14, 0.10, 0.09, 0.08, 0.08, 0.07, 0.05, 0.05, 0.04])
channels = ["Search", "Social media", "Friend", "Email", "Online ads"]
n_cust = 3200
signup = START + pd.to_timedelta(rng.integers(0, (END - START).days - 20, n_cust), unit="D")
customers = pd.DataFrame({
    "customer_id": np.arange(1001, 1001 + n_cust),
    "country": rng.choice(countries, n_cust, p=cweights),
    "signup_date": np.sort(signup.values),
    "channel": rng.choice(channels, n_cust, p=[0.34, 0.24, 0.14, 0.12, 0.16]),
})
customers["signup_date"] = pd.to_datetime(customers["signup_date"]).dt.date

# ---------------- orders ----------------
# monthly demand: steady growth, a summer dip and a strong November and December
months = pd.period_range("2024-01", "2025-12", freq="M")
season = {1: 0.80, 2: 0.78, 3: 0.88, 4: 0.92, 5: 0.95, 6: 0.85,
          7: 0.82, 8: 0.86, 9: 0.96, 10: 1.05, 11: 1.45, 12: 1.70}
order_rows, oid = [], 100001
loyalty = rng.gamma(1.2, 1.0, n_cust)
for i, m in enumerate(months):
    base = 520 * (1 + 0.11 * i / 12) * season[m.month]
    n = rng.poisson(base)
    first_day = m.start_time
    days_in = m.days_in_month
    eligible = customers.index[pd.to_datetime(customers["signup_date"]) <= m.end_time]
    w = loyalty[eligible] / loyalty[eligible].sum()
    cust_idx = rng.choice(eligible, n, p=w)
    prod_idx = rng.choice(len(products), n, p=popularity)
    for c, p in zip(cust_idx, prod_idx):
        day = first_day + pd.Timedelta(days=int(rng.integers(0, days_in)))
        signup_day = pd.Timestamp(customers.at[c, "signup_date"])
        if day < signup_day:
            day = signup_day
        qty = int(rng.choice([1, 1, 1, 1, 1, 2, 2, 3]))
        price = products.at[p, "price"]
        status = rng.choice(["completed", "cancelled", "refunded"], p=[0.92, 0.05, 0.03])
        order_rows.append([oid, int(customers.at[c, "customer_id"]), products.at[p, "product_id"],
                           qty, round(price * qty, 2), day.date(), status])
        oid += 1
orders = pd.DataFrame(order_rows, columns=["order_id", "customer_id", "product_id",
                                           "quantity", "amount", "order_date", "status"])
orders = orders.sort_values(["order_date", "order_id"]).reset_index(drop=True)
orders["order_id"] = np.arange(100001, 100001 + len(orders))

# ---------------- planted problems for Chapter 2 ----------------
safe = orders.index[orders.index > 50]                   # keep the first rows clean for orders.head()
bad = rng.choice(safe, 60, replace=False)
neg, typo, future, orphan = bad[:5], bad[5], bad[6:8], bad[8:12]
bulk = bad[12]                                            # a real, very large order (a cafe buying mugs)
mug = products.loc[products["name"] == "Ceramic Mug"].iloc[0]
orders.loc[bulk, ["product_id", "quantity", "amount", "status"]] = [mug["product_id"], 60, round(60 * mug["price"], 2), "completed"]

# ---------------- the finance team's trusted monthly totals ----------------
# taken from the payment provider, so they reflect what customers really paid
done = orders[orders["status"] == "completed"]
finance = (done.groupby(pd.to_datetime(done["order_date"]).dt.to_period("M"))["amount"]
           .sum().round(2).rename("revenue").rename_axis("month").reset_index())
finance["month"] = finance["month"].astype(str)

# the problems below are mistakes in the shop's own export, so finance does not contain them
orders.loc[neg, "amount"] = -orders.loc[neg, "amount"]   # a minus sign added by mistake
orders.loc[typo, "amount"] = orders.loc[typo, "amount"] * 100   # a decimal point typed in the wrong place
orders.loc[future, "order_date"] = [pd.Timestamp("2052-03-14").date(), pd.Timestamp("2205-11-02").date()]
orders.loc[orphan, "customer_id"] = [9001, 9002, 9003, 9004]     # customers that do not exist
dups = orders.loc[rng.choice(safe, 30, replace=False)]   # rows exported twice
orders = pd.concat([orders, dups]).sort_values(["order_date", "order_id"]).reset_index(drop=True)
missing = rng.choice(customers.index, 64, replace=False)
customers.loc[missing, "country"] = np.nan

# ---------------- visits ----------------
steps = ["home", "product", "cart", "checkout", "purchase"]
vis_rows, vid = [], 1
for i, m in enumerate(months):
    n = rng.poisson(2600 * (1 + 0.11 * i / 12) * season[m.month])
    days = rng.integers(0, m.days_in_month, n)
    device = rng.choice(["mobile", "desktop", "tablet"], n, p=[0.58, 0.34, 0.08])
    for d, dev in zip(days, device):
        # each visitor goes one step further with these chances; mobile drops off more at checkout
        go = [0.62, 0.38, 0.62 if dev == "desktop" else 0.48, 0.70]
        reach = 0
        while reach < 4 and rng.random() < go[reach]:
            reach += 1
        known = rng.random() < (0.85 if reach >= 3 else 0.45)
        cid = int(rng.choice(customers["customer_id"])) if known else np.nan
        vis_rows.append([vid, (m.start_time + pd.Timedelta(days=int(d))).date(), cid, dev, steps[reach]])
        vid += 1
visits = pd.DataFrame(vis_rows, columns=["visit_id", "visit_date", "customer_id", "device", "furthest_step"])
visits["customer_id"] = visits["customer_id"].astype("Int64")

for name, df in [("customers", customers), ("products", products), ("orders", orders),
                 ("visits", visits), ("finance_monthly", finance)]:
    df.to_csv(f"{name}.csv", index=False)
    print(name, df.shape)

# ---------------- the cleaned orders from the end of Chapter 2 ----------------
clean = orders.drop_duplicates().copy()
clean["amount"] = clean["amount"].abs()
prices = products.set_index("product_id")["price"]
expected = (clean["product_id"].map(prices) * clean["quantity"]).round(2)
wrong = clean["amount"].round(2) != expected
clean.loc[wrong, "amount"] = expected[wrong]
real_dates = {101825: "2024-05-05", 107017: "2025-01-30"}
moved = clean["order_id"].isin(real_dates.keys())
clean["order_date"] = clean["order_date"].astype(str)
clean.loc[moved, "order_date"] = clean.loc[moved, "order_id"].map(real_dates)
clean = clean.sort_values(["order_date", "order_id"]).reset_index(drop=True)
clean.to_csv("orders_clean.csv", index=False)
print("orders_clean", clean.shape)

# ---------------- deliveries (Chapter 9) ----------------
# two couriers deliver the completed orders. Swift Parcel mostly gets the easy city
# deliveries, Coastline Post mostly the harder rural ones, which sets up Simpson's paradox.
drng = np.random.default_rng(2027)
done_clean = clean[clean["status"] == "completed"]
city = drng.random(len(done_clean)) < 0.55
courier = np.where(city,
                   np.where(drng.random(len(done_clean)) < 0.80, "Swift Parcel", "Coastline Post"),
                   np.where(drng.random(len(done_clean)) < 0.30, "Swift Parcel", "Coastline Post"))
on_time_chance = np.select([city & (courier == "Swift Parcel"), city, courier == "Swift Parcel"],
                           [0.88, 0.92, 0.62], 0.68)
on_time = drng.random(len(done_clean)) < on_time_chance
promised = np.where(city, 2, 4)
days = np.where(on_time, promised - drng.integers(0, 2, len(done_clean)),
                promised + drng.integers(1, 4, len(done_clean)))
deliveries = pd.DataFrame({"order_id": done_clean["order_id"].values,
                           "courier": courier,
                           "area": np.where(city, "city", "rural"),
                           "days_taken": days,
                           "on_time": on_time})
deliveries.to_csv("deliveries.csv", index=False)
print("deliveries", deliveries.shape)

# ---------------- the advert experiment (Chapter 10) ----------------
# in March 2026 marketing picked 16,000 people who had visited but never bought,
# showed online adverts to a random half and nothing to the other half,
# and recorded who bought something within four weeks
arng = np.random.default_rng(2028)
n_people = 16000
group = arng.permutation(np.repeat(["advert", "no advert"], n_people // 2))
bought = arng.random(n_people) < np.where(group == "advert", 0.031, 0.024)
spend = np.where(bought, arng.choice(products["price"], n_people) * arng.choice([1, 1, 1, 2], n_people), 0.0)
ad_test = pd.DataFrame({"person_id": np.arange(1, n_people + 1), "group": group,
                        "bought": bought, "spend": spend.round(2)})
ad_test.to_csv("ad_test.csv", index=False)
print("ad_test", ad_test.shape)

# ---------------- reviews and the checkout survey (Chapter 11) ----------------
# customers could leave a star rating and a short review after delivery. The text is
# written the way real people write: mixed capitals, extra spaces and punctuation.
trng = np.random.default_rng(2029)
phr = {
    ("delivery", 1): ["arrived quickly", "fast delivery", "came a day early", "delivery was quick"],
    ("delivery", 0): ["delivery was late", "arrived three days late", "took ages to arrive",
                      "late delivery and no updates", "the courier was very slow"],
    ("quality", 1): ["great quality", "beautiful and well made", "feels really solid", "lovely colour",
                     "excellent quality"],
    ("quality", 0): ["poor quality", "broke after a week", "cheaper looking than the photos",
                     "the colour was not as shown", "disappointing quality"],
    ("value", 1): ["good value for money", "worth every penny", "great price"],
    ("value", 0): ["too expensive for what it is", "overpriced"],
    ("packaging", 1): ["nicely packaged", "beautifully wrapped"],
    ("packaging", 0): ["arrived damaged", "the box was crushed", "badly packed and scratched"],
    ("service", 1): ["friendly customer service", "quick reply from support"],
    ("service", 0): ["no reply from customer service", "support was unhelpful"],
}
openers = {5: ["Love it", "Perfect", "Absolutely love it", "Really happy"],
           4: ["Very nice", "Happy with it", "Not bad at all", "Pretty good"],
           3: ["It is ok", "Average", "Mixed feelings"],
           2: ["Not great", "Disappointed", "Not happy"],
           1: ["Terrible", "Awful", "Very disappointed", "Would not buy again"]}
rated = deliveries.sample(1900, random_state=7).sort_values("order_id")
rev_rows = []
for k, row in enumerate(rated.itertuples(), start=1):
    late = not row.on_time
    star_p = [0.10, 0.17, 0.25, 0.28, 0.20] if late else [0.02, 0.04, 0.10, 0.32, 0.52]
    stars = int(trng.choice([1, 2, 3, 4, 5], p=star_p))
    good = stars >= 4
    parts = [str(trng.choice(openers[stars]))]
    themes = ["quality", "value", "packaging", "service"]
    if late and trng.random() < 0.75:
        parts.append(str(trng.choice(phr[("delivery", 0)])))
    elif not late and trng.random() < 0.25:
        parts.append(str(trng.choice(phr[("delivery", 1)])))
    for th in trng.choice(themes, int(trng.integers(1, 3)), replace=False, p=[0.5, 0.2, 0.15, 0.15]):
        tone = 1 if good else (0 if stars <= 2 else int(trng.random() < 0.5))
        parts.append(str(trng.choice(phr[(th, tone)])))
    text = ", ".join(parts[:1] + [p for p in parts[1:]])
    style = trng.random()
    if style < 0.15:
        text = text.upper()
    elif style < 0.30:
        text = text.lower()
    if trng.random() < 0.3:
        text = text + str(trng.choice(["!!", "!!!", ".", " :)", "..."]))
    if trng.random() < 0.2:
        text = "  " + text.replace(", ", ",  ") + " "
    rev_rows.append([k, row.order_id, stars, text])
reviews = pd.DataFrame(rev_rows, columns=["review_id", "order_id", "rating", "review"])
reviews.to_csv("reviews.csv", index=False)
print("reviews", reviews.shape)

answers = {
    "delivery cost": ["the delivery cost only appeared at the very end", "shipping fee was a surprise",
                      "Delivery charge was higher than I expected", "did not see the postage cost until checkout"],
    "account": ["I did not want to create an account", "forced to register before paying",
                "too many questions, why do I need an account", "had to sign up just to buy one mug"],
    "payment on phone": ["the card form kept zooming in on my phone", "pay button was hidden under the keyboard",
                         "page froze when I pressed pay on my phone", "could not type my card number on mobile",
                         "the payment page was tiny on my phone"],
    "trust": ["was not sure the payment page was secure", "never heard of the shop so I was nervous"],
    "no problem": ["no problems at all", "it was easy", "nothing, quick and simple", "all fine"],
    "other": ["I changed my mind about the colour", "wanted to compare prices first",
              "my cat walked on the keyboard"],
}
srows = []
for k in range(1, 431):
    dev = str(trng.choice(["mobile", "desktop", "tablet"], p=[0.58, 0.34, 0.08]))
    p = [0.21, 0.16, 0.29, 0.07, 0.23, 0.04] if dev != "desktop" else [0.29, 0.23, 0.02, 0.10, 0.32, 0.04]
    theme = str(trng.choice(list(answers), p=p))
    srows.append([k, dev, str(trng.choice(answers[theme]))])
survey = pd.DataFrame(srows, columns=["response_id", "device", "answer"])
survey.to_csv("checkout_survey.csv", index=False)
print("checkout_survey", survey.shape)
