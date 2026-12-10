-- =====================================================================
-- Sales Analytics Project: classic SQL queries (DuckDB dialect)
-- Tables: customers, orders, order_items, products
-- Paste each query into Metabase: New -> SQL query -> pick "Sales".
-- Suggested chart type is written above each query.
-- =====================================================================


-- 1. KPI: Total revenue            (chart: Number)
SELECT ROUND(SUM(amount)) AS total_revenue
FROM orders
WHERE status = 'Completed';


-- 2. KPI: Total completed orders   (chart: Number)
SELECT COUNT(*) AS total_orders
FROM orders
WHERE status = 'Completed';


-- 3. KPI: Average order value      (chart: Number)
SELECT ROUND(AVG(amount), 2) AS avg_order_value
FROM orders
WHERE status = 'Completed';


-- 4. Monthly revenue trend         (chart: Line)
SELECT DATE_TRUNC('month', order_date) AS month,
       SUM(amount) AS revenue
FROM orders
WHERE status = 'Completed'
GROUP BY 1
ORDER BY 1;


-- 5. Month-over-month growth       (chart: Table)   CTE + LAG window function
WITH monthly AS (
    SELECT DATE_TRUNC('month', order_date) AS month,
           SUM(amount) AS revenue
    FROM orders
    WHERE status = 'Completed'
    GROUP BY 1
)
SELECT month,
       revenue,
       LAG(revenue) OVER (ORDER BY month) AS prev_month_revenue,
       ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY month))
             / LAG(revenue) OVER (ORDER BY month), 1) AS growth_pct
FROM monthly
ORDER BY month;


-- 6. Running total                 (chart: Area)    window SUM
SELECT order_date,
       SUM(amount) AS daily_revenue,
       SUM(SUM(amount)) OVER (ORDER BY order_date) AS running_total
FROM orders
WHERE status = 'Completed'
GROUP BY order_date
ORDER BY order_date;


-- 7. Revenue by city with % share  (chart: Bar)
SELECT c.city,
       SUM(o.amount) AS revenue,
       ROUND(100.0 * SUM(o.amount) / SUM(SUM(o.amount)) OVER (), 1) AS pct_of_total
FROM orders o
JOIN customers c ON c.customer_id = o.customer_id
WHERE o.status = 'Completed'
GROUP BY c.city
ORDER BY revenue DESC;


-- 8. Top 10 customers with rank    (chart: Table)   RANK window function
SELECT c.name,
       c.city,
       SUM(o.amount) AS revenue,
       RANK() OVER (ORDER BY SUM(o.amount) DESC) AS revenue_rank
FROM orders o
JOIN customers c ON c.customer_id = o.customer_id
WHERE o.status = 'Completed'
GROUP BY c.name, c.city
ORDER BY revenue_rank
LIMIT 10;


-- 9. Top 3 products per category   (chart: Table)   ROW_NUMBER + PARTITION BY
WITH product_sales AS (
    SELECT p.category,
           p.product_name,
           SUM(oi.quantity * p.price) AS revenue
    FROM order_items oi
    JOIN products p ON p.product_id = oi.product_id
    JOIN orders o ON o.order_id = oi.order_id
    WHERE o.status = 'Completed'
    GROUP BY p.category, p.product_name
),
ranked AS (
    SELECT *,
           ROW_NUMBER() OVER (PARTITION BY category ORDER BY revenue DESC) AS rn
    FROM product_sales
)
SELECT category, product_name, revenue
FROM ranked
WHERE rn <= 3
ORDER BY category, revenue DESC;


-- 10. Customer loyalty groups      (chart: Pie or Bar)   CASE WHEN
WITH cust AS (
    SELECT customer_id, COUNT(*) AS orders_count
    FROM orders
    WHERE status = 'Completed'
    GROUP BY customer_id
)
SELECT CASE WHEN orders_count = 1 THEN 'One-time'
            WHEN orders_count <= 5 THEN 'Occasional (2-5)'
            ELSE 'Loyal (6+)' END AS customer_type,
       COUNT(*) AS customers
FROM cust
GROUP BY 1
ORDER BY customers DESC;


-- 11. Order status split           (chart: Pie)
SELECT status,
       COUNT(*) AS orders,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct
FROM orders
GROUP BY status;


-- 12. Customers who never ordered  (chart: Table)   LEFT JOIN ... IS NULL
SELECT c.customer_id, c.name, c.city
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.customer_id
WHERE o.order_id IS NULL;


-- 13. METABASE ONLY: query with dashboard filters
-- After pasting, set variable "city" = Text and "start_date" = Date.
-- [[ ]] means "apply this condition only if the filter box is filled".
-- (This one will NOT run in plain DuckDB, only inside Metabase.)
SELECT DATE_TRUNC('month', o.order_date) AS month,
       SUM(o.amount) AS revenue
FROM orders o
JOIN customers c ON c.customer_id = o.customer_id
WHERE o.status = 'Completed'
  [[AND c.city = {{city}}]]
  [[AND o.order_date >= {{start_date}}]]
GROUP BY 1
ORDER BY 1;
