-- Customer repeat-purchase summary.
-- customer_unique_id identifies a customer across their order-specific customer_id records.
WITH customer_orders AS (
    SELECT
        customer_unique_id,
        COUNT(DISTINCT order_id) AS lifetime_orders,
        MIN(order_purchase_timestamp) AS first_order_at,
        MAX(order_purchase_timestamp) AS most_recent_order_at,
        SUM(COALESCE(item_revenue, 0)) AS lifetime_merchandise_revenue
    FROM order_level_analytics
    WHERE customer_unique_id IS NOT NULL
    GROUP BY customer_unique_id
)
SELECT
    COUNT(*) AS customer_count,
    COUNT(*) FILTER (WHERE lifetime_orders = 1) AS one_time_customers,
    COUNT(*) FILTER (WHERE lifetime_orders > 1) AS repeat_customers,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE lifetime_orders > 1)
        / NULLIF(COUNT(*), 0), 2
    ) AS repeat_customer_rate_pct,
    AVG(lifetime_orders::numeric) AS average_orders_per_customer,
    AVG(lifetime_merchandise_revenue) AS average_lifetime_merchandise_revenue
FROM customer_orders;
