"""Chapter 6: Joining and Grouping with SQL -- the code from the book, run top to bottom."""


# Joining Tables with JOIN

import sqlite3
import pandas as pd

conn = sqlite3.connect("harbor.db")
tables = {"customers": "customers.csv", "products": "products.csv",
          "orders": "orders_clean.csv", "visits": "visits.csv"}
for name, file in tables.items():
    pd.read_csv(file).to_sql(name, conn, if_exists="replace", index=False)

def run(query):
    return pd.read_sql_query(query, conn)

run("""
SELECT o.order_id, p.name, p.category, o.amount
FROM orders AS o
JOIN products AS p ON o.product_id = p.product_id
LIMIT 3
""")

run("""
SELECT o.order_id, c.country, p.name, o.amount
FROM orders AS o
JOIN customers AS c ON o.customer_id = c.customer_id
JOIN products AS p ON o.product_id = p.product_id
LIMIT 3
""")


# Inner Joins and Left Joins

run("""
SELECT COUNT(*) AS orders
FROM orders AS o
JOIN customers AS c ON o.customer_id = c.customer_id
""")

run("""
SELECT o.order_id, o.customer_id, c.country
FROM orders AS o
LEFT JOIN customers AS c ON o.customer_id = c.customer_id
WHERE c.customer_id IS NULL
""")

run("""
SELECT COUNT(*) AS customers
FROM customers AS c
LEFT JOIN orders AS o ON c.customer_id = o.customer_id
WHERE o.order_id IS NULL
""")


# Grouping Rows with GROUP BY

run("""
SELECT p.category, ROUND(SUM(o.amount), 2) AS revenue
FROM orders AS o
JOIN products AS p ON o.product_id = p.product_id
WHERE o.status = 'completed'
GROUP BY p.category
ORDER BY revenue DESC
""")

run("""
SELECT COALESCE(c.country, 'Unknown') AS country,
       ROUND(SUM(o.amount), 2) AS revenue,
       COUNT(*) AS orders,
       COUNT(DISTINCT o.customer_id) AS customers
FROM orders AS o
LEFT JOIN customers AS c ON o.customer_id = c.customer_id
WHERE o.status = 'completed'
GROUP BY COALESCE(c.country, 'Unknown')
ORDER BY revenue DESC
LIMIT 5
""")

run("""
SELECT c.channel, COUNT(*) AS customers
FROM customers AS c
LEFT JOIN orders AS o ON c.customer_id = o.customer_id
WHERE o.order_id IS NULL
GROUP BY c.channel
ORDER BY customers DESC
""")

run("""
SELECT SUBSTR(o.order_date, 1, 4) AS year, p.category,
       ROUND(SUM(o.amount), 0) AS revenue
FROM orders AS o
JOIN products AS p ON o.product_id = p.product_id
WHERE o.status = 'completed' AND p.category IN ('Lighting', 'Storage')
GROUP BY year, p.category
ORDER BY p.category, year
""")


# Filtering Groups with HAVING

try:
    run("""
    SELECT customer_id, SUM(amount) AS spent
    FROM orders
    WHERE SUM(amount) > 1000
    GROUP BY customer_id
    """)
except Exception as error:  # this cell fails on purpose
    print(type(error).__name__ + ":", error)

run("""
SELECT customer_id, COUNT(*) AS orders, ROUND(SUM(amount), 2) AS spent
FROM orders
WHERE status = 'completed'
GROUP BY customer_id
HAVING SUM(amount) > 1000
ORDER BY spent DESC
LIMIT 5
""")


# SQL or pandas: Which to Use

categories = run("""
SELECT p.category, ROUND(SUM(o.amount), 2) AS revenue
FROM orders AS o
JOIN products AS p ON o.product_id = p.product_id
WHERE o.status = 'completed'
GROUP BY p.category
ORDER BY revenue DESC
""")
total = categories["revenue"].sum()
categories["share"] = (categories["revenue"] / total * 100).round(1)
categories


# Practice and Review

run("""
SELECT c.channel, ROUND(SUM(o.amount), 2) AS revenue
FROM orders AS o
JOIN customers AS c ON o.customer_id = c.customer_id
WHERE o.status = 'completed'
GROUP BY c.channel
ORDER BY revenue DESC
""")

run("""
SELECT p.category, ROUND(AVG(o.amount), 2) AS average_order
FROM orders AS o
JOIN products AS p ON o.product_id = p.product_id
WHERE o.status = 'completed'
GROUP BY p.category
ORDER BY average_order DESC
""")

run("""
SELECT COUNT(*) AS customers
FROM (SELECT customer_id
      FROM orders
      WHERE status = 'completed'
      GROUP BY customer_id
      HAVING COUNT(*) >= 30)
""")

run("""
SELECT p.product_id, p.name
FROM products AS p
LEFT JOIN orders AS o ON p.product_id = o.product_id
WHERE o.order_id IS NULL
""")
