"""Load the processed Olist analytics CSVs into a local PostgreSQL database.

By default this connects to the local database `olist_analytics` using the
current operating-system username and PostgreSQL's local socket/TCP auth.
Set DATABASE_URL in the environment to override the connection.
"""

from __future__ import annotations

import getpass
import os
from pathlib import Path

import pandas as pd
from sqlalchemy import URL, create_engine, text
from sqlalchemy.engine import Engine


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

# CSV filename (without extension) -> PostgreSQL table name.
TABLE_FILES = {
    "orders_clean": "orders_clean.csv",
    "customers_clean": "customers_clean.csv",
    "products_clean": "products_clean.csv",
    "order_items_enriched": "order_items_enriched.csv",
    "order_reviews_clean": "order_reviews_clean.csv",
    "order_level_analytics": "order_level_analytics.csv",
}

# CSV ingestion initially creates text columns. Cast known date/time fields
# explicitly so downstream PostgreSQL date functions work after every reload.
TIMESTAMP_COLUMNS = {
    "orders_clean": [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ],
    "order_items_enriched": ["shipping_limit_date"],
    "order_reviews_clean": ["review_creation_date", "review_answer_timestamp"],
    "order_level_analytics": [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ],
}


def build_engine() -> Engine:
    """Create a SQLAlchemy engine without hard-coding local credentials."""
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


def load_tables(engine: Engine) -> dict[str, int]:
    """Load all configured CSVs and return the number of rows per table."""
    missing = [
        filename
        for filename in TABLE_FILES.values()
        if not (PROCESSED_DIR / filename).is_file()
    ]
    if missing:
        missing_list = "\n".join(f"  - {name}" for name in missing)
        raise FileNotFoundError(
            "Processed CSV files are missing. Run "
            "'PYTHONPATH=. python scripts/build_analytics.py' first.\n"
            f"Missing files:\n{missing_list}"
        )

    row_counts: dict[str, int] = {}
    with engine.begin() as connection:
        for table_name, filename in TABLE_FILES.items():
            csv_path = PROCESSED_DIR / filename
            dataframe = pd.read_csv(csv_path)

            # Replace only this project's target table; never drop the database.
            dataframe.to_sql(
                name=table_name,
                con=connection,
                schema="public",
                if_exists="replace",
                index=False,
                chunksize=5_000,
            )
            row_counts[table_name] = len(dataframe)

            # Restore timestamp types after pandas creates/replaces the table.
            for column_name in TIMESTAMP_COLUMNS.get(table_name, []):
                connection.execute(
                    text(
                        f'ALTER TABLE public."{table_name}" '
                        f'ALTER COLUMN "{column_name}" TYPE TIMESTAMP '
                        f'USING NULLIF("{column_name}"::text, \'\')::TIMESTAMP'
                    )
                )

        # Confirm the tables exist and PostgreSQL can read their row counts.
        for table_name, expected_rows in row_counts.items():
            actual_rows = connection.execute(
                text(f'SELECT COUNT(*) FROM public."{table_name}"')
            ).scalar_one()
            if actual_rows != expected_rows:
                raise RuntimeError(
                    f"Row-count mismatch for {table_name}: "
                    f"expected {expected_rows}, found {actual_rows}"
                )

    return row_counts


def main() -> None:
    engine = build_engine()
    try:
        counts = load_tables(engine)
        print("Processed Olist tables loaded successfully:")
        for table_name, row_count in counts.items():
            print(f"  {table_name}: {row_count:,} rows")
        print("\nDatabase: olist_analytics")
        print("Schema: public")
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
