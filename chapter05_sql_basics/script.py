"""Chapter 5: SQL Basics -- the code from the book, run top to bottom."""


# Running SQL from a Notebook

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
SELECT *
FROM orders
LIMIT 3
""")


# Choosing Columns with SELECT

run("""
SELECT order_id, amount, order_date
FROM orders
LIMIT 3
""")

run("""
SELECT DISTINCT category
FROM products
""")


# Filtering Rows with WHERE

run("""
SELECT order_id, product_id, amount, order_date
FROM orders
WHERE customer_id = 1003
""")

run("""
SELECT COUNT(*) AS orders
FROM orders
WHERE status = 'cancelled' OR status = 'refunded' AND amount > 100
""")

run("""
SELECT COUNT(*) AS orders
FROM orders
WHERE (status = 'cancelled' OR status = 'refunded') AND amount > 100
""")

run("""
SELECT name, price
FROM products
WHERE name LIKE '%Lamp%'
""")

run("""
SELECT COUNT(*) AS customers
FROM customers
WHERE country = NULL
""")

run("""
SELECT COUNT(*) AS customers
FROM customers
WHERE country IS NULL
""")


# Sorting and Limiting Results

run("""
SELECT order_id, quantity, amount
FROM orders
ORDER BY amount DESC
LIMIT 5
""")

run("""
SELECT order_id, amount, order_date
FROM orders
WHERE status = 'completed'
  AND amount > 200
  AND order_date BETWEEN '2025-12-01' AND '2025-12-31'
ORDER BY amount DESC
LIMIT 3
""")


# Calculated Columns and Simple Totals

run("""
SELECT order_id, quantity, amount, amount / quantity AS unit_price
FROM orders
WHERE quantity > 1
LIMIT 3
""")

run("""
SELECT COUNT(*) AS big_orders
FROM orders
WHERE status = 'completed'
  AND amount > 200
  AND order_date BETWEEN '2025-12-01' AND '2025-12-31'
""")

run("""
SELECT COUNT(*) AS orders,
       ROUND(SUM(amount), 2) AS revenue,
       ROUND(AVG(amount), 2) AS average_order,
       MAX(amount) AS largest
FROM orders
WHERE status = 'completed' AND order_date LIKE '2025%'
""")

run("""
SELECT COUNT(DISTINCT customer_id) AS customers
FROM orders
WHERE status = 'completed' AND order_date LIKE '2025%'
""")


# Practice and Review

run("""
SELECT name, price
FROM products
WHERE category = 'Kitchen'
ORDER BY price DESC
""")

run("""
SELECT COUNT(*) AS customers
FROM customers
WHERE country IN ('France', 'Germany', 'Netherlands')
""")

run("""
SELECT COUNT(*) AS products
FROM products
WHERE price BETWEEN 20 AND 30
""")

run("""
SELECT COUNT(*) AS visits
FROM visits
WHERE customer_id IS NULL
""")

run("""
SELECT order_id, quantity, amount, order_date
FROM orders
WHERE order_date LIKE '2024%'
ORDER BY amount DESC
LIMIT 3
""")
