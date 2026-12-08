-- Delivered-order product category performance at order-item grain.
-- Join to the one-row-per-order mart to exclude non-delivered orders.
-- Do not join raw payments or reviews directly to item rows.
SELECT
    COALESCE(oi.product_category_name, 'Unknown') AS product_category,
    COUNT(*) AS units_sold,
    COUNT(DISTINCT oi.order_id) AS orders_containing_category,
    SUM(oi.price) AS merchandise_revenue,
    SUM(oi.freight_value) AS freight_value,
    AVG(oi.price) AS average_item_price
FROM order_items_enriched oi
JOIN order_level_analytics o ON o.order_id = oi.order_id
WHERE o.order_status = 'delivered'
GROUP BY 1
ORDER BY merchandise_revenue DESC;
