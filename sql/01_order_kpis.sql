-- Order-level KPIs by order status, using the validated order-grain mart.
-- Merchandise revenue, freight, and recorded payment value remain separate.
SELECT
    order_status,
    COUNT(*) AS order_count,
    SUM(COALESCE(item_revenue, 0)) AS merchandise_revenue,
    SUM(COALESCE(freight_total, 0)) AS freight_revenue,
    SUM(COALESCE(payment_total, 0)) AS recorded_payment_value,
    AVG(item_count::numeric) AS average_items_per_order
FROM order_level_analytics
GROUP BY order_status
ORDER BY order_count DESC;
