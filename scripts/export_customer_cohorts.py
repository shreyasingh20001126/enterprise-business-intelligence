"""Export the complete customer cohort-retention grid for Tableau.

Uses the same cohort definition as sql/08_customer_cohorts.sql:
first observed purchase month, with distinct customers active in each
subsequent calendar month. Zero-activity cohort ages are retained.
"""

from __future__ import annotations

import getpass
import os
from pathlib import Path

import pandas as pd
from sqlalchemy import URL, create_engine


PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = PROJECT_ROOT / "reports" / "generated"
OUTPUT_PATH = OUTPUT_DIR / "customer_cohort_retention.csv"

QUERY = """
WITH customer_months AS (
    SELECT DISTINCT
        customer_unique_id,
        DATE_TRUNC('month', order_purchase_timestamp)::date AS activity_month
    FROM order_level_analytics
    WHERE customer_unique_id IS NOT NULL
),
customer_cohorts AS (
    SELECT customer_unique_id, MIN(activity_month) AS cohort_month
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
ORDER BY grid.cohort_month, grid.cohort_age_month
"""


def build_engine():
    database_url = os.getenv("DATABASE_URL")
    if database_url:
        return create_engine(database_url, pool_pre_ping=True)

    url = URL.create(
        drivername="postgresql+psycopg",
        username=getpass.getuser(),
        host="localhost",
        port=5432,
        database="olist_analytics",
    )
    return create_engine(url, pool_pre_ping=True)


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    engine = build_engine()
    try:
        dataframe = pd.read_sql_query(QUERY, engine)
        dataframe.to_csv(OUTPUT_PATH, index=False)
    finally:
        engine.dispose()

    print(f"Exported {len(dataframe):,} cohort-age rows to:")
    print(OUTPUT_PATH)
    print("\nColumns:")
    print(", ".join(dataframe.columns))


if __name__ == "__main__":
    main()
