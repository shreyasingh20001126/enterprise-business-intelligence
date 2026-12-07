"""Business-key, relationship and status-aware checks for Olist source tables."""
from __future__ import annotations

import pandas as pd


PRIMARY_KEYS = {
    "orders": ["order_id"],
    "customers": ["customer_id"],
    "items": ["order_id", "order_item_id"],
    "payments": ["order_id", "payment_sequential"],
    "products": ["product_id"],
    "reviews": ["order_id", "review_id"],
}

FOREIGN_KEYS = [
    ("orders", "customer_id", "customers", "customer_id"),
    ("items", "order_id", "orders", "order_id"),
    ("items", "product_id", "products", "product_id"),
    ("payments", "order_id", "orders", "order_id"),
    ("reviews", "order_id", "orders", "order_id"),
]


def audit_olist_data(tables: dict[str, pd.DataFrame]) -> dict:
    """Summarise key uniqueness, foreign-key coverage and order-date missingness."""
    missing_tables = sorted(set(PRIMARY_KEYS) - set(tables))
    if missing_tables:
        raise ValueError(f"Missing tables required for audit: {missing_tables}")

    key_checks = {}
    for table, columns in PRIMARY_KEYS.items():
        frame = tables[table]
        absent = sorted(set(columns) - set(frame.columns))
        if absent:
            raise ValueError(f"{table} is missing key columns: {absent}")
        key_checks[table] = {
            "key_columns": columns,
            "rows": int(len(frame)),
            "distinct_key_rows": int(frame[columns].drop_duplicates().shape[0]),
            "duplicate_key_rows": int(frame.duplicated(columns).sum()),
            "null_key_rows": int(frame[columns].isna().any(axis=1).sum()),
        }

    relationship_checks = []
    for child, child_col, parent, parent_col in FOREIGN_KEYS:
        child_values = tables[child][child_col].dropna()
        parent_values = set(tables[parent][parent_col].dropna().unique())
        unmatched = int((~child_values.isin(parent_values)).sum())
        relationship_checks.append({
            "child_table": child,
            "child_column": child_col,
            "parent_table": parent,
            "parent_column": parent_col,
            "non_null_child_values": int(len(child_values)),
            "unmatched_child_values": unmatched,
        })

    orders = tables["orders"]
    date_columns = [
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
    ]
    absent_dates = sorted(set(date_columns + ["order_status"]) - set(orders.columns))
    if absent_dates:
        raise ValueError(f"orders is missing audit columns: {absent_dates}")
    missing_dates_by_status = (
        orders.groupby("order_status", dropna=False)[date_columns]
        .apply(lambda group: group.isna().sum())
        .astype(int)
        .to_dict(orient="index")
    )

    return {
        "primary_key_checks": key_checks,
        "foreign_key_checks": relationship_checks,
        "missing_order_dates_by_status": missing_dates_by_status,
    }
