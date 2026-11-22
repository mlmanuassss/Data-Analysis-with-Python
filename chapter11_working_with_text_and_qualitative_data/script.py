"""Chapter 11: Working with Text and Qualitative Data -- code from the book, run top to bottom."""


# Numbers Tell You What, Words Tell You Why
import pandas as pd

reviews = pd.read_csv("reviews.csv")
reviews["rating"].value_counts().sort_index()

reviews[reviews["rating"] == 1]["review"].head(4).tolist()


# Cleaning Text for Analysis
reviews.loc[[1, 2], "review"].tolist()

clean = reviews["review"].str.lower()
clean = clean.str.replace(r"[^a-z ]", " ", regex=True)
reviews["clean"] = clean.str.split().str.join(" ")
reviews.loc[[1, 2], "clean"].tolist()


# Counting Words and Phrases
words = reviews["clean"].str.split().explode()
print(len(words), words.nunique())

stop = ["it", "and", "the", "was", "a", "to", "for", "with", "of", "at",
        "all", "is", "after", "what", "as", "than", "from", "very",
        "really", "not", "no", "i", "on", "in"]

unhappy = reviews[reviews["rating"] <= 2]
unhappy_words = unhappy["clean"].str.split().explode()
unhappy_words[~unhappy_words.isin(stop)].value_counts().head(8)

def bigrams(text):
    w = text.split()
    return [a + " " + b for a, b in zip(w, w[1:])]

unhappy["clean"].apply(bigrams).explode().value_counts().head(3)


# A Simple Measure of Sentiment
positive = ["love", "perfect", "great", "happy", "good", "lovely",
            "beautiful", "excellent", "nice", "quick", "fast",
            "worth", "solid", "friendly", "early"]
negative = ["late", "slow", "poor", "broke", "disappointed",
            "disappointing", "damaged", "crushed", "overpriced",
            "expensive", "terrible", "awful", "unhelpful",
            "scratched", "badly", "bad"]

def sentiment(text):
    w = text.split()
    return sum(x in positive for x in w) - sum(x in negative for x in w)

reviews["sentiment"] = reviews["clean"].apply(sentiment)
reviews.groupby("rating")["sentiment"].mean().round(2)

odd = reviews[(reviews["rating"] >= 4) & (reviews["sentiment"] <= 0)]
odd["review"].head(2).tolist()


# Coding Open Ended Responses into Themes
codebook = {
    "delivery cost": ["delivery cost", "shipping", "delivery charge", "postage"],
    "account": ["account", "register", "sign up"],
    "payment on phone": ["phone", "mobile", "keyboard"],
    "trust": ["secure", "nervous"],
    "no problem": ["no problem", "easy", "simple", "fine"],
}

def code_answer(answer):
    answer = answer.lower()
    for theme, keywords in codebook.items():
        if any(k in answer for k in keywords):
            return theme
    return "uncoded"

survey = pd.read_csv("checkout_survey.csv")
survey["theme"] = survey["answer"].apply(code_answer)
survey["theme"].value_counts()

survey[survey["answer"].str.contains("keyboard")]["answer"].value_counts()

shares = pd.crosstab(survey["device"], survey["theme"], normalize="index")
(shares * 100).round(1)[["payment on phone", "delivery cost", "account"]]


# Bringing Words and Numbers Together
deliveries = pd.read_csv("deliveries.csv")
both = reviews.merge(deliveries, on="order_id")
both.groupby("on_time")["rating"].mean().round(2)

complaint = "late|slow|ages|courier"
both["delivery_complaint"] = both["clean"].str.contains(complaint)
both.groupby("on_time")["delivery_complaint"].mean().round(3)


# Practice and Review

# What Comes Next