-- Product category performance at order-item grain.
-- Do not join raw payments or reviews directly to item rows.
SELECT
    COALESCE(product_category_name, 'Unknown') AS product_category,
    COUNT(*) AS units_sold,
    COUNT(DISTINCT order_id) AS orders_containing_category,
    SUM(price) AS merchandise_revenue,
    SUM(freight_value) AS freight_value,
    AVG(price) AS average_item_price
FROM order_items_enriched
GROUP BY 1
ORDER BY merchandise_revenue DESC;
