"""Chapter 7: Advanced SQL -- the code from the book, run top to bottom."""


# Subqueries: A Query Inside a Query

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
SELECT ROUND(AVG(amount), 2) AS average
FROM orders
WHERE status = 'completed'
""")

run("""
SELECT COUNT(*) AS orders
FROM orders
WHERE status = 'completed'
  AND amount > (SELECT AVG(amount) FROM orders WHERE status = 'completed')
""")

run("""
SELECT COUNT(*) AS customers
FROM customers
WHERE customer_id IN (
    SELECT o.customer_id
    FROM orders AS o
    JOIN products AS p ON o.product_id = p.product_id
    WHERE p.category = 'Lighting' AND o.status = 'completed'
)
""")


# CTEs: Giving Each Step a Name

run("""
WITH spend AS (
    SELECT customer_id, SUM(amount) AS spent, COUNT(*) AS orders
    FROM orders
    WHERE status = 'completed'
    GROUP BY customer_id
)
SELECT COUNT(*) AS customers,
       ROUND(AVG(spent), 2) AS average_spend,
       ROUND(AVG(orders), 1) AS average_orders
FROM spend
""")


# CASE: Labels Inside a Query

run("""
SELECT CASE
           WHEN amount < 30 THEN 'small'
           WHEN amount < 100 THEN 'medium'
           ELSE 'large'
       END AS size,
       COUNT(*) AS orders,
       ROUND(SUM(amount), 0) AS revenue
FROM orders
WHERE status = 'completed'
GROUP BY size
ORDER BY revenue DESC
""")

run("""
WITH spend AS (
    SELECT customer_id, SUM(amount) AS spent
    FROM orders
    WHERE status = 'completed'
    GROUP BY customer_id
)
SELECT CASE
           WHEN spent >= 1000 THEN 'loyal'
           WHEN spent >= 300 THEN 'regular'
           ELSE 'occasional'
       END AS segment,
       COUNT(*) AS customers,
       ROUND(SUM(spent), 0) AS revenue
FROM spend
GROUP BY segment
ORDER BY revenue DESC
""")


# Window Functions

run("""
WITH categories AS (
    SELECT p.category, SUM(o.amount) AS revenue
    FROM orders AS o
    JOIN products AS p ON o.product_id = p.product_id
    WHERE o.status = 'completed'
    GROUP BY p.category
)
SELECT category, ROUND(revenue, 0) AS revenue,
       ROUND(100.0 * revenue / SUM(revenue) OVER (), 1) AS share
FROM categories
ORDER BY revenue DESC
""")

run("""
SELECT name, price,
       ROUND(AVG(price) OVER (PARTITION BY category), 2) AS category_average
FROM products
WHERE category = 'Lighting'
ORDER BY price DESC
""")


# Rankings and the Top Items in Each Group

run("""
SELECT name, price,
       RANK() OVER (ORDER BY price DESC) AS rank,
       DENSE_RANK() OVER (ORDER BY price DESC) AS dense_rank,
       ROW_NUMBER() OVER (ORDER BY price DESC, name) AS row_number
FROM products
WHERE price BETWEEN 39 AND 45
ORDER BY price DESC, name
""")

run("""
WITH product_sales AS (
    SELECT p.category, p.name, SUM(o.amount) AS revenue
    FROM orders AS o
    JOIN products AS p ON o.product_id = p.product_id
    WHERE o.status = 'completed'
    GROUP BY p.category, p.name
),
ranked AS (
    SELECT category, name, ROUND(revenue, 0) AS revenue,
           RANK() OVER (PARTITION BY category ORDER BY revenue DESC) AS rank
    FROM product_sales
)
SELECT category, name, revenue
FROM ranked
WHERE rank = 1
ORDER BY revenue DESC
""")


# Running Totals and Month-over-Month Change

run("""
WITH monthly AS (
    SELECT SUBSTR(order_date, 1, 7) AS month, ROUND(SUM(amount), 2) AS revenue
    FROM orders
    WHERE status = 'completed' AND order_date LIKE '2025%'
    GROUP BY month
)
SELECT month, revenue,
       ROUND(SUM(revenue) OVER (ORDER BY month), 2) AS running_total
FROM monthly
""").tail(3)

run("""
WITH monthly AS (
    SELECT SUBSTR(order_date, 1, 7) AS month, SUM(amount) AS revenue
    FROM orders
    WHERE status = 'completed'
    GROUP BY month
)
SELECT month, ROUND(revenue, 0) AS revenue,
       ROUND(LAG(revenue) OVER (ORDER BY month), 0) AS previous,
       ROUND(100.0 * (revenue / LAG(revenue) OVER (ORDER BY month) - 1), 1)
           AS change
FROM monthly
ORDER BY month DESC
LIMIT 4
""")

run("""
WITH monthly AS (
    SELECT SUBSTR(order_date, 1, 7) AS month, SUM(amount) AS revenue
    FROM orders
    WHERE status = 'completed'
    GROUP BY month
)
SELECT month, ROUND(revenue, 0) AS revenue,
       ROUND(100.0 * (revenue / LAG(revenue, 12) OVER (ORDER BY month) - 1), 1)
           AS vs_last_year
FROM monthly
ORDER BY month DESC
LIMIT 4
""")


# Practice and Review

run("""
WITH priced AS (
    SELECT category, price,
           AVG(price) OVER (PARTITION BY category) AS category_average
    FROM products
)
SELECT category, COUNT(*) AS above_average
FROM priced
WHERE price > category_average
GROUP BY category
""")

run("""
WITH lighting_buyers AS (
    SELECT o.customer_id
    FROM orders AS o
    JOIN products AS p ON o.product_id = p.product_id
    WHERE p.category = 'Lighting' AND o.status = 'completed'
)
SELECT COUNT(*) AS customers
FROM customers
WHERE customer_id IN (SELECT customer_id FROM lighting_buyers)
""")

run("""
WITH spend AS (
    SELECT customer_id, SUM(amount) AS spent
    FROM orders
    WHERE status = 'completed'
    GROUP BY customer_id
)
SELECT CASE
           WHEN spent >= 1500 THEN 'loyal'
           WHEN spent >= 300 THEN 'regular'
           ELSE 'occasional'
       END AS segment,
       COUNT(*) AS customers,
       ROUND(SUM(spent), 0) AS revenue
FROM spend
GROUP BY segment
ORDER BY revenue DESC
""")

top3 = run("""
WITH product_sales AS (
    SELECT p.category, p.name, SUM(o.amount) AS revenue
    FROM orders AS o
    JOIN products AS p ON o.product_id = p.product_id
    WHERE o.status = 'completed'
    GROUP BY p.category, p.name
),
ranked AS (
    SELECT category, name, ROUND(revenue, 0) AS revenue,
           RANK() OVER (PARTITION BY category ORDER BY revenue DESC) AS rank
    FROM product_sales
)
SELECT category, rank, name, revenue
FROM ranked
WHERE rank <= 3
ORDER BY category, rank
""")
top3[top3["category"].isin(["Decor", "Storage"])]
