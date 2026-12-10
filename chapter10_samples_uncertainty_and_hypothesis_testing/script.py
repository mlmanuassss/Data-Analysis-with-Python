"""Chapter 10: Samples, Uncertainty and Hypothesis Testing -- the code from the book, run top to bottom."""


# Samples and Populations

import pandas as pd

orders = pd.read_csv("orders_clean.csv")
completed = orders[orders["status"] == "completed"]
amount = completed["amount"]
sample = amount.sample(100, random_state=7)
print(round(sample.mean(), 2), round(amount.mean(), 2))  # 59.14 61.16

for seed in [7, 2, 3]:
    other = amount.sample(100, random_state=seed)
    print(seed, round(other.mean(), 2))


# How Much a Sample Can Wobble

means = [amount.sample(100, random_state=i).mean() for i in range(1000)]
means = pd.Series(means)
print(round(means.std(), 2))  # 4.18
print(round(means.min(), 2), round(means.max(), 2))  # 49.21 74.8

for n in [25, 100, 400]:
    m = [amount.sample(n, random_state=i).mean() for i in range(1000)]
    rule = amount.std() / n ** 0.5
    print(n, round(pd.Series(m).std(), 2), round(rule, 2))


# Confidence Intervals

se = sample.std() / 10
low = sample.mean() - 1.96 * se
high = sample.mean() + 1.96 * se
print(round(low, 2), round(high, 2))  # 51.33 66.94

hits = 0
for i in range(1000):
    s = amount.sample(100, random_state=i)
    margin = 1.96 * s.std() / 10
    hits += s.mean() - margin <= amount.mean() <= s.mean() + margin
print(hits)  # 940


# The Idea Behind a Hypothesis Test

from scipy import stats

print(round(stats.binomtest(60, 100).pvalue, 3))  # 0.057


# Comparing Two Groups with a t Test

month = completed["order_date"].str[5:7]
december = completed[month == "12"]["amount"]
rest = completed[month != "12"]["amount"]
print(round(december.mean(), 2), round(rest.mean(), 2))  # 60.05 61.35

result = stats.ttest_ind(december, rest, equal_var=False)
print(round(result.statistic, 2), round(result.pvalue, 3))  # -1.24 0.217


# Comparing Categories with a Chi-Square Test

visits = pd.read_csv("visits.csv")
visits["bought"] = visits["furthest_step"] == "purchase"

counts = pd.crosstab(visits["device"], visits["bought"])
counts

result = stats.chi2_contingency(counts)
print(round(result.statistic, 1), f"{result.pvalue:.1e}")  # 92.5 8.2e-21


# Running an A/B Test

ads = pd.read_csv("ad_test.csv")
ads.groupby("group")["bought"].agg(["sum", "count", "mean"])

table = pd.crosstab(ads["group"], ads["bought"])
print(round(stats.chi2_contingency(table).pvalue, 4))  # 0.0028

rates = ads.groupby("group")["bought"].mean()
diff = rates["advert"] - rates["no advert"]
se = (rates * (1 - rates) / 8000).sum() ** 0.5
low, high = diff - 1.96 * se, diff + 1.96 * se
print(round(diff * 100, 2))  # 0.76
print(round(low * 100, 2), round(high * 100, 2))  # 0.27 1.25

ads.groupby("group")["spend"].sum()


# Practice and Review

m = [amount.sample(50, random_state=i).mean() for i in range(1000)]
rule = amount.std() / 50 ** 0.5
print(round(pd.Series(m).std(), 2), round(rule, 2))  # 6.3 6.16

spend = completed.groupby("customer_id")["amount"].sum()
s = spend.sample(200, random_state=7)
se = s.std() / 200 ** 0.5
print(round(s.mean(), 2))  # 347.74
print(round(s.mean() - 1.96 * se, 2), round(s.mean() + 1.96 * se, 2))  # 291.32 404.15

day = pd.to_datetime(completed["order_date"]).dt.dayofweek
weekend = completed[day >= 5]["amount"]
weekday = completed[day < 5]["amount"]
print(round(weekend.mean(), 2), round(weekday.mean(), 2))  # 60.46 61.43
result = stats.ttest_ind(weekend, weekday, equal_var=False)
print(round(result.statistic, 2), round(result.pvalue, 3))  # -1.17 0.241

small = visits[visits["device"] != "desktop"]
pair = pd.crosstab(small["device"], small["bought"])
print(round(stats.chi2_contingency(pair).pvalue, 3))  # 0.923
