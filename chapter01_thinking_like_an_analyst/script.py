"""Chapter 1: Thinking Like an Analyst -- the code from the book, run top to bottom."""


# Meeting the Shop: Harbour and Home

import pandas as pd

customers = pd.read_csv("customers.csv")
products = pd.read_csv("products.csv")
orders = pd.read_csv("orders.csv")
visits = pd.read_csv("visits.csv")

orders.head()


# Practice and Review

visits.head()
