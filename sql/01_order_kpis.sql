-- Order-level KPIs. Run after loading the Olist tables into a SQL database.
-- Revenue here is the sum of item price + freight value; payment totals are
-- intentionally kept separate to avoid silently mixing different measures.
WITH item_totals AS (
    SELECT
        order_id,
        SUM(price) AS merchandise_value,
        SUM(freight_value) AS freight_value,
        COUNT(*) AS item_count
    FROM order_items
    GROUP BY order_id
),
payment_totals AS (
    SELECT order_id, SUM(payment_value) AS payment_value
    FROM order_payments
    GROUP BY order_id
)
SELECT
    o.order_status,
    COUNT(DISTINCT o.order_id) AS order_count,
    SUM(COALESCE(i.merchandise_value, 0)) AS merchandise_revenue,
    SUM(COALESCE(i.freight_value, 0)) AS freight_revenue,
    SUM(COALESCE(p.payment_value, 0)) AS recorded_payment_value,
    AVG(i.item_count) AS average_items_per_order
FROM orders AS o
LEFT JOIN item_totals AS i ON o.order_id = i.order_id
LEFT JOIN payment_totals AS p ON o.order_id = p.order_id
GROUP BY o.order_status
ORDER BY order_count DESC;
