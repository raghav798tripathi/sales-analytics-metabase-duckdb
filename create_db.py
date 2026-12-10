"""Step 1: creates sales.duckdb with two starter tables (customers, orders).
Run once. Stop Metabase first if it is running."""
import duckdb

con = duckdb.connect("sales.duckdb")

con.execute("""
CREATE OR REPLACE TABLE customers AS
SELECT i AS customer_id,
       'Customer ' || i AS name,
       (['Delhi','Mumbai','Pune','Jaipur'])[1 + i % 4] AS city
FROM range(1, 201) t(i);
""")

con.execute("""
CREATE OR REPLACE TABLE orders AS
SELECT i AS order_id,
       1 + (i * 7) % 200 AS customer_id,
       DATE '2026-01-01' + CAST(i % 300 AS INTEGER) AS order_date,
       ROUND(500 + (i * 37) % 4500, 2) AS amount
FROM range(1, 2001) t(i);
""")

print(con.execute("""
SELECT city, SUM(amount) AS revenue
FROM orders JOIN customers USING (customer_id)
GROUP BY city
""").fetchall())

con.close()
