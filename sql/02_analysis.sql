-- Business questions answered with SQL.
-- In MySQL Workbench: click inside one query and press Ctrl+Enter to run it.
-- Revenue = quantity x price after discount. Only completed orders count.

USE sales_db;

-- Q1. What are total orders, revenue and profit?
SELECT
    COUNT(DISTINCT o.order_id) AS total_orders,
    ROUND(SUM(oi.quantity * p.unit_price * (1 - oi.discount)), 2) AS revenue,
    ROUND(SUM(oi.quantity * (p.unit_price * (1 - oi.discount) - p.unit_cost)), 2) AS profit
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
JOIN products p ON p.product_id = oi.product_id
WHERE o.status = 'Completed';

-- Q2. How does revenue change month by month? (GROUP BY a date)
SELECT
    DATE_FORMAT(o.order_date, '%Y-%m') AS month,
    ROUND(SUM(oi.quantity * p.unit_price * (1 - oi.discount)), 2) AS revenue
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
JOIN products p ON p.product_id = oi.product_id
WHERE o.status = 'Completed'
GROUP BY DATE_FORMAT(o.order_date, '%Y-%m')
ORDER BY month;

-- Q3. Which categories keep the most profit from each sale? (profit margin)
SELECT
    p.category,
    ROUND(SUM(oi.quantity * p.unit_price * (1 - oi.discount)), 2) AS revenue,
    ROUND(100 * SUM(oi.quantity * (p.unit_price * (1 - oi.discount) - p.unit_cost))
        / SUM(oi.quantity * p.unit_price * (1 - oi.discount)), 1) AS margin_percent
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
JOIN products p ON p.product_id = oi.product_id
WHERE o.status = 'Completed'
GROUP BY p.category
ORDER BY margin_percent DESC;

-- Q4. Who are the top 10 customers? (ORDER BY + LIMIT)
SELECT
    c.customer_id,
    c.customer_name,
    c.region,
    ROUND(SUM(oi.quantity * p.unit_price * (1 - oi.discount)), 2) AS revenue
FROM customers c
JOIN orders o ON o.customer_id = c.customer_id
JOIN order_items oi ON oi.order_id = o.order_id
JOIN products p ON p.product_id = oi.product_id
WHERE o.status = 'Completed'
GROUP BY c.customer_id, c.customer_name, c.region
ORDER BY revenue DESC
LIMIT 10;

-- Q5. What is the best-selling product in each category? (CTE + window function)
WITH product_sales AS (
    SELECT
        p.category,
        p.product_name,
        SUM(oi.quantity * p.unit_price * (1 - oi.discount)) AS revenue
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    JOIN products p ON p.product_id = oi.product_id
    WHERE o.status = 'Completed'
    GROUP BY p.category, p.product_name
),
ranked AS (
    SELECT
        category,
        product_name,
        revenue,
        RANK() OVER (PARTITION BY category ORDER BY revenue DESC) AS sales_rank
    FROM product_sales
)
SELECT category, product_name, ROUND(revenue, 2) AS revenue
FROM ranked
WHERE sales_rank = 1
ORDER BY revenue DESC;

-- Q6. How much of each region's orders are returned? (CASE WHEN)
SELECT
    c.region,
    COUNT(*) AS total_orders,
    SUM(CASE WHEN o.status = 'Returned' THEN 1 ELSE 0 END) AS returned_orders,
    ROUND(100.0 * SUM(CASE WHEN o.status = 'Returned' THEN 1 ELSE 0 END) / COUNT(*), 1) AS return_percent
FROM orders o
JOIN customers c ON c.customer_id = o.customer_id
GROUP BY c.region
ORDER BY return_percent DESC;
