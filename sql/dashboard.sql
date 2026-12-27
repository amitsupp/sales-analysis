-- The query the dashboard uses: one row per product sold in a completed order.
SELECT
    o.order_id,
    o.order_date,
    c.region,
    p.category,
    p.product_name,
    oi.quantity,
    oi.quantity * p.unit_price * (1 - oi.discount) AS revenue,
    oi.quantity * (p.unit_price * (1 - oi.discount) - p.unit_cost) AS profit
FROM orders o
JOIN customers c ON c.customer_id = o.customer_id
JOIN order_items oi ON oi.order_id = o.order_id
JOIN products p ON p.product_id = oi.product_id
WHERE o.status = 'Completed'
