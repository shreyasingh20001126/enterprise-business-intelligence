-- Delivered-order regional performance at order grain.
-- Revenue is merchandise value; freight is shown separately.
SELECT
    customer_state,
    COUNT(*) AS order_count,
    COUNT(DISTINCT customer_unique_id) AS unique_customers,
    SUM(COALESCE(item_revenue, 0)) AS merchandise_revenue,
    SUM(COALESCE(freight_total, 0)) AS freight_value,
    AVG(average_review_score) AS average_review_score
FROM order_level_analytics
WHERE order_status = 'delivered'
GROUP BY customer_state
ORDER BY merchandise_revenue DESC;
