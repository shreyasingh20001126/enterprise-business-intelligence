-- Monthly customer cohort retention with a complete cohort-age grid.
-- Cohort month is each customer's first observed purchase month.
-- Retention counts customers with at least one order in each cohort-age month.
-- Months with no returning customers are retained with zero active customers.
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
cohort_sizes AS (
    SELECT cohort_month, COUNT(*) AS cohort_size
    FROM customer_cohorts
    GROUP BY cohort_month
),
cohort_activity AS (
    SELECT
        cc.cohort_month,
        (
            EXTRACT(YEAR FROM AGE(cm.activity_month, cc.cohort_month)) * 12
            + EXTRACT(MONTH FROM AGE(cm.activity_month, cc.cohort_month))
        )::int AS cohort_age_month,
        COUNT(DISTINCT cm.customer_unique_id) AS active_customers
    FROM customer_months cm
    JOIN customer_cohorts cc USING (customer_unique_id)
    GROUP BY cc.cohort_month, cohort_age_month
),
max_activity AS (
    SELECT MAX(activity_month) AS max_activity_month
    FROM customer_months
),
cohort_age_grid AS (
    SELECT
        cs.cohort_month,
        ages.cohort_age_month,
        cs.cohort_size
    FROM cohort_sizes cs
    CROSS JOIN max_activity ma
    CROSS JOIN LATERAL generate_series(
        0,
        (
            EXTRACT(YEAR FROM AGE(ma.max_activity_month, cs.cohort_month)) * 12
            + EXTRACT(MONTH FROM AGE(ma.max_activity_month, cs.cohort_month))
        )::int
    ) AS ages(cohort_age_month)
)
SELECT
    grid.cohort_month,
    grid.cohort_age_month,
    grid.cohort_size,
    COALESCE(activity.active_customers, 0) AS active_customers,
    ROUND(
        100.0 * COALESCE(activity.active_customers, 0)
        / NULLIF(grid.cohort_size, 0),
        2
    ) AS retention_rate_pct
FROM cohort_age_grid grid
LEFT JOIN cohort_activity activity
    ON activity.cohort_month = grid.cohort_month
    AND activity.cohort_age_month = grid.cohort_age_month
ORDER BY grid.cohort_month, grid.cohort_age_month;
