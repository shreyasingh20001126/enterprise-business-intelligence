-- Customer RFM segmentation summary using the available order history.
-- Recency is measured from the latest purchase date in this dataset extract.
-- Monetary value is merchandise item price only; freight is excluded.
WITH snapshot AS (
    SELECT MAX(order_purchase_timestamp) AS snapshot_date
    FROM order_level_analytics
),
customer_rfm AS (
    SELECT
        customer_unique_id,
        (SELECT snapshot_date FROM snapshot)::date
            - MAX(order_purchase_timestamp)::date AS recency_days,
        COUNT(DISTINCT order_id) AS frequency,
        SUM(COALESCE(item_revenue, 0)) AS monetary_value
    FROM order_level_analytics
    WHERE customer_unique_id IS NOT NULL
    GROUP BY customer_unique_id
),
scored AS (
    SELECT
        *,
        NTILE(5) OVER (ORDER BY recency_days DESC) AS recency_score,
        NTILE(5) OVER (ORDER BY frequency ASC) AS frequency_score,
        NTILE(5) OVER (ORDER BY monetary_value ASC) AS monetary_score
    FROM customer_rfm
),
segmented AS (
    SELECT
        *,
        CASE
            WHEN recency_score >= 4 AND frequency_score >= 4 AND monetary_score >= 4
                THEN 'High-value active'
            WHEN recency_score >= 4 AND frequency_score <= 2
                THEN 'Recent new / developing'
            WHEN recency_score <= 2 AND frequency_score >= 3
                THEN 'At-risk previously active'
            WHEN frequency_score = 1 AND recency_score <= 2
                THEN 'Hibernating one-time'
            ELSE 'Regular / needs nurturing'
        END AS customer_segment
    FROM scored
)
SELECT
    customer_segment,
    COUNT(*) AS customer_count,
    ROUND(AVG(recency_days)::numeric, 1) AS average_recency_days,
    ROUND(AVG(frequency)::numeric, 2) AS average_orders,
    ROUND(AVG(monetary_value)::numeric, 2) AS average_merchandise_value
FROM segmented
GROUP BY customer_segment
ORDER BY customer_count DESC;
