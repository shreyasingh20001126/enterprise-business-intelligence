"""Create grain-safe cleaned Olist tables and an order-level analytics mart."""
from __future__ import annotations

from pathlib import Path
import pandas as pd

ORDER_DATE_COLUMNS = [
    "order_purchase_timestamp",
    "order_approved_at",
    "order_delivered_carrier_date",
    "order_delivered_customer_date",
    "order_estimated_delivery_date",
]
ITEM_DATE_COLUMNS = ["shipping_limit_date"]
REVIEW_DATE_COLUMNS = ["review_creation_date", "review_answer_timestamp"]


def _require(tables: dict[str, pd.DataFrame], names: set[str]) -> None:
    missing = sorted(names - set(tables))
    if missing:
        raise ValueError(f"Missing required Olist tables: {missing}")


def build_analytics_tables(tables: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    """Clean source tables and build an order-grain mart without join fan-out.

    Raw review associations are retained. Review metrics distinguish association
    counts from distinct review IDs because review_id repeats across orders.
    """
    _require(tables, {"orders", "customers", "items", "payments", "products", "reviews"})

    orders = tables["orders"].copy()
    customers = tables["customers"].copy()
    items = tables["items"].copy()
    payments = tables["payments"].copy()
    products = tables["products"].copy()
    reviews = tables["reviews"].copy()

    for column in ORDER_DATE_COLUMNS:
        if column in orders:
            orders[column] = pd.to_datetime(orders[column], errors="coerce")
    for column in ITEM_DATE_COLUMNS:
        if column in items:
            items[column] = pd.to_datetime(items[column], errors="coerce")
    for column in REVIEW_DATE_COLUMNS:
        if column in reviews:
            reviews[column] = pd.to_datetime(reviews[column], errors="coerce")

    # Keep products with incomplete attributes; missing categories are explicit.
    products["product_category_name"] = (
        products["product_category_name"].fillna("Unknown").astype("string")
    )

    # Product enrichment is performed at item grain, with a many-to-one check.
    items_enriched = items.merge(
        products,
        on="product_id",
        how="left",
        validate="many_to_one",
        suffixes=("", "_product"),
    )

    item_metrics = (
        items.groupby("order_id", as_index=False)
        .agg(
            item_count=("order_item_id", "count"),
            item_revenue=("price", "sum"),
            freight_total=("freight_value", "sum"),
        )
    )
    payment_metrics = (
        payments.groupby("order_id", as_index=False)
        .agg(
            payment_count=("payment_sequential", "count"),
            payment_total=("payment_value", "sum"),
        )
    )
    review_metrics = (
        reviews.groupby("order_id", as_index=False)
        .agg(
            review_association_count=("review_id", "size"),
            distinct_review_count=("review_id", "nunique"),
            average_review_score=("review_score", "mean"),
        )
    )

    # These summaries are each one row per order before joining to orders.
    order_mart = orders.merge(
        customers, on="customer_id", how="left", validate="many_to_one"
    )
    order_mart = order_mart.merge(
        item_metrics, on="order_id", how="left", validate="one_to_one"
    )
    order_mart = order_mart.merge(
        payment_metrics, on="order_id", how="left", validate="one_to_one"
    )
    order_mart = order_mart.merge(
        review_metrics, on="order_id", how="left", validate="one_to_one"
    )

    order_mart["delivery_duration_days"] = (
        order_mart["order_delivered_customer_date"]
        - order_mart["order_purchase_timestamp"]
    ).dt.total_seconds() / 86400
    order_mart["estimated_delivery_days"] = (
        order_mart["order_estimated_delivery_date"]
        - order_mart["order_purchase_timestamp"]
    ).dt.total_seconds() / 86400
    order_mart["delivery_delay_days"] = (
        order_mart["order_delivered_customer_date"]
        - order_mart["order_estimated_delivery_date"]
    ).dt.total_seconds() / 86400

    if order_mart["order_id"].duplicated().any():
        raise AssertionError("Order mart must contain exactly one row per order")
    if len(order_mart) != len(orders):
        raise AssertionError("Order mart must preserve the source order population")

    return {
        "orders_clean": orders,
        "customers_clean": customers,
        "products_clean": products,
        "order_items_enriched": items_enriched,
        "order_reviews_clean": reviews,
        "order_level_analytics": order_mart,
    }


def save_analytics_tables(
    analytics_tables: dict[str, pd.DataFrame], output_dir: str | Path
) -> dict[str, int]:
    """Write processed CSV outputs and return their row counts."""
    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)
    row_counts = {}
    for name, frame in analytics_tables.items():
        frame.to_csv(destination / f"{name}.csv", index=False)
        row_counts[name] = int(len(frame))
    return row_counts
