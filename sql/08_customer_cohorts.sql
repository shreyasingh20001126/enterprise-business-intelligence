-- Monthly customer cohort retention.
-- Cohort month is each customer's first observed purchase month.
-- Retention counts customers with at least one order in each later month.
WITH customer_months AS (
    SELECT DISTINCT
        customer_unique_id,
        DATE_TRUNC('month', order_purchase_timestamp)::date AS activity_month
    FROM order_level_analytics
    WHERE customer_unique_id IS NOT NULL
),
customer_cohorts AS (
    SELECT
        customer_unique_id,
        MIN(activity_month) AS cohort_month
    FROM customer_months
    GROUP BY customer_unique_id
),
cohort_activity AS (
    SELECT
        cm.customer_unique_id,
        cc.cohort_month,
        cm.activity_month,
        (
            EXTRACT(YEAR FROM AGE(cm.activity_month, cc.cohort_month)) * 12
            + EXTRACT(MONTH FROM AGE(cm.activity_month, cc.cohort_month))
        )::int AS cohort_age_month
    FROM customer_months cm
    JOIN customer_cohorts cc USING (customer_unique_id)
),
cohort_sizes AS (
    SELECT cohort_month, COUNT(*) AS cohort_size
    FROM customer_cohorts
    GROUP BY cohort_month
)
SELECT
    ca.cohort_month,
    ca.cohort_age_month,
    cs.cohort_size,
    COUNT(DISTINCT ca.customer_unique_id) AS active_customers,
    ROUND(
        100.0 * COUNT(DISTINCT ca.customer_unique_id)
        / NULLIF(cs.cohort_size, 0),
        2
    ) AS retention_rate_pct
FROM cohort_activity ca
JOIN cohort_sizes cs USING (cohort_month)
GROUP BY ca.cohort_month, ca.cohort_age_month, cs.cohort_size
ORDER BY ca.cohort_month, ca.cohort_age_month;
