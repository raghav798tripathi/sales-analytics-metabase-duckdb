"""Step 2: adds products, order_items and rebuilds orders (with status).
Safe to re-run. Stop Metabase first (Ctrl + C in its window)."""
import duckdb

con = duckdb.connect("sales.duckdb")

# 1) Products: 20 products in 5 categories
con.execute("""
CREATE OR REPLACE TABLE products AS
SELECT i AS product_id,
       'Product ' || i AS product_name,
       (['Electronics','Fashion','Home','Grocery','Sports'])[1 + i % 5] AS category,
       ROUND(200 + (i * 53) % 1800, 2) AS price
FROM range(1, 21) t(i);
""")

# 2) Order items: 1 to 3 products inside each order
con.execute("""
CREATE OR REPLACE TABLE order_items AS
SELECT ROW_NUMBER() OVER (ORDER BY i, k) AS item_id,
       i AS order_id,
       1 + (i * 3 + k * 7) % 20 AS product_id,
       1 + (i + k) % 4 AS quantity
FROM range(1, 2001) t(i)
CROSS JOIN range(0, 3) r(k)
WHERE k <= i % 3;
""")

# 3) Orders rebuilt: adds status, amount = sum of its items
con.execute("""
CREATE OR REPLACE TABLE orders AS
SELECT b.order_id, b.customer_id, b.order_date, b.status,
       ROUND(SUM(oi.quantity * p.price), 2) AS amount
FROM (
    SELECT i AS order_id,
           1 + CAST(FLOOR(200 * ((((i * 37) % 1000) / 1000.0) + (((i * 91 + 13) % 997) / 997.0)) / 2) AS INTEGER) AS customer_id,
           DATE '2026-01-01' + CAST(i % 300 AS INTEGER) AS order_date,
           (['Completed','Completed','Completed','Returned','Cancelled'])[1 + (i // 7) % 5] AS status
    FROM range(1, 2001) t(i)
) b
JOIN order_items oi ON oi.order_id = b.order_id
JOIN products p ON p.product_id = oi.product_id
GROUP BY b.order_id, b.customer_id, b.order_date, b.status;
""")

print(con.execute("SHOW TABLES").fetchall())
print(con.execute("SELECT COUNT(*), ROUND(SUM(amount)) FROM orders").fetchall())
con.close()
