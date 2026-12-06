-- Monthly commercial performance.
-- Merchandise revenue is item price only; freight and recorded payments remain separate.
SELECT
    DATE_TRUNC('month', order_purchase_timestamp)::date AS order_month,
    COUNT(*) AS order_count,
    COUNT(DISTINCT customer_unique_id) AS unique_customers,
    SUM(COALESCE(item_revenue, 0)) AS merchandise_revenue,
    SUM(COALESCE(freight_total, 0)) AS freight_value,
    SUM(COALESCE(payment_total, 0)) AS recorded_payment_value,
    AVG(item_count::numeric) AS average_items_per_order
FROM order_level_analytics
GROUP BY 1
ORDER BY 1;
