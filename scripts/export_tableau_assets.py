"""Export all supporting datasets for the executive Tableau dashboard.

Run after scripts/load_postgres.py. Outputs are written to reports/generated.
All monetary values are BRL. Merchandise revenue is not profit.
"""

from __future__ import annotations

import getpass
import os
from pathlib import Path

import pandas as pd
from sqlalchemy import URL, create_engine, text

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "generated"

QUERIES = {
    "executive_kpi_summary": """
        SELECT
            COUNT(*) FILTER (WHERE order_status = 'delivered') AS delivered_orders,
            ROUND(SUM(item_revenue) FILTER (WHERE order_status = 'delivered')::numeric, 2) AS merchandise_revenue_brl,
            COUNT(DISTINCT customer_unique_id) FILTER (WHERE order_status = 'delivered') AS unique_delivered_customers,
            ROUND(
                SUM(item_revenue) FILTER (WHERE order_status = 'delivered')::numeric
                / NULLIF(COUNT(*) FILTER (WHERE order_status = 'delivered'), 0),
                2
            ) AS average_order_value_brl
        FROM order_level_analytics
    """,
    "regional_performance_tableau": """
        SELECT
            c.customer_state AS state,
            COUNT(DISTINCT o.order_id) AS orders,
            COUNT(DISTINCT o.customer_unique_id) AS unique_customers,
            ROUND(SUM(o.item_revenue)::numeric, 2) AS merchandise_revenue_brl,
            ROUND(AVG(o.average_review_score)::numeric, 2) AS average_review_score
        FROM order_level_analytics o
        JOIN customers_clean c ON c.customer_id = o.customer_id
        WHERE o.order_status = 'delivered'
        GROUP BY c.customer_state
        ORDER BY merchandise_revenue_brl DESC
    """,
    "category_performance_tableau": """
        SELECT
            COALESCE(p.product_category_name, 'Unknown') AS product_category,
            COUNT(DISTINCT oi.order_id) AS orders,
            COUNT(*) AS units_sold,
            ROUND(SUM(oi.price)::numeric, 2) AS merchandise_revenue_brl,
            ROUND(AVG(oi.price)::numeric, 2) AS average_item_price_brl
        FROM order_items_enriched oi
        LEFT JOIN products_clean p ON p.product_id = oi.product_id
        JOIN order_level_analytics o ON o.order_id = oi.order_id
        WHERE o.order_status = 'delivered'
        GROUP BY COALESCE(p.product_category_name, 'Unknown')
        ORDER BY merchandise_revenue_brl DESC
    """,
}

def make_engine():
    database_url = os.getenv("DATABASE_URL")
    if database_url:
        return create_engine(database_url, pool_pre_ping=True)
    return create_engine(URL.create(
        drivername="postgresql+psycopg",
        username=getpass.getuser(),
        host="localhost",
        port=5432,
        database="olist_analytics",
    ), pool_pre_ping=True)

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    engine = make_engine()
    try:
        for name, query in QUERIES.items():
            frame = pd.read_sql_query(text(query), engine)
            path = OUT / f"{name}.csv"
            frame.to_csv(path, index=False)
            print(f"{name}: {len(frame):,} rows -> {path}")
    finally:
        engine.dispose()
    print("\nAll Tableau supporting datasets exported.")

if __name__ == "__main__":
    main()
