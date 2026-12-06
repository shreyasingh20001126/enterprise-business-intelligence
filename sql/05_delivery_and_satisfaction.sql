-- Delivery and satisfaction by order status.
-- Delay is delivered date minus estimated date: positive means late.
SELECT
    order_status,
    COUNT(*) AS order_count,
    COUNT(delivery_delay_days) AS orders_with_observed_delivery,
    ROUND(AVG(delivery_duration_days)::numeric, 2) AS avg_delivery_duration_days,
    ROUND(AVG(delivery_delay_days)::numeric, 2) AS avg_delivery_delay_days,
    ROUND(AVG(average_review_score)::numeric, 2) AS avg_review_score,
    COUNT(average_review_score) AS orders_with_review
FROM order_level_analytics
GROUP BY order_status
ORDER BY order_count DESC;
