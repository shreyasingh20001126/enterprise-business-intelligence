import pandas as pd

from src.olist_transform import build_analytics_tables


def sample_tables():
    return {
        "orders": pd.DataFrame({
            "order_id": ["o1", "o2"],
            "customer_id": ["c1", "c2"],
            "order_status": ["delivered", "canceled"],
            "order_purchase_timestamp": ["2018-01-01 00:00:00", "2018-01-02 00:00:00"],
            "order_approved_at": ["2018-01-01 01:00:00", None],
            "order_delivered_carrier_date": ["2018-01-02 00:00:00", None],
            "order_delivered_customer_date": ["2018-01-03 00:00:00", None],
            "order_estimated_delivery_date": ["2018-01-04 00:00:00", "2018-01-05 00:00:00"],
        }),
        "customers": pd.DataFrame({
            "customer_id": ["c1", "c2"],
            "customer_unique_id": ["u1", "u2"],
            "customer_city": ["City A", "City B"],
        }),
        "items": pd.DataFrame({
            "order_id": ["o1", "o1"],
            "order_item_id": [1, 2],
            "product_id": ["p1", "p1"],
            "price": [10.0, 20.0],
            "freight_value": [2.0, 3.0],
            "shipping_limit_date": ["2018-01-02", "2018-01-02"],
        }),
        "payments": pd.DataFrame({
            "order_id": ["o1", "o1"],
            "payment_sequential": [1, 2],
            "payment_value": [15.0, 20.0],
        }),
        "products": pd.DataFrame({
            "product_id": ["p1"],
            "product_category_name": [None],
        }),
        "reviews": pd.DataFrame({
            "review_id": ["r1", "r1"],
            "order_id": ["o1", "o2"],
            "review_score": [5, 5],
            "review_creation_date": ["2018-01-04", "2018-01-04"],
            "review_answer_timestamp": ["2018-01-05", "2018-01-05"],
        }),
    }


def test_order_mart_preserves_one_row_per_order_and_avoids_join_fanout():
    result = build_analytics_tables(sample_tables())
    mart = result["order_level_analytics"].set_index("order_id")

    assert len(mart) == 2
    assert mart.index.is_unique
    assert mart.loc["o1", "item_count"] == 2
    assert mart.loc["o1", "item_revenue"] == 30.0
    assert mart.loc["o1", "freight_total"] == 5.0
    assert mart.loc["o1", "payment_count"] == 2
    assert mart.loc["o1", "payment_total"] == 35.0
    assert mart.loc["o1", "review_association_count"] == 1
    assert mart.loc["o2", "distinct_review_count"] == 1


def test_missing_product_category_is_labelled_unknown_without_dropping_product():
    result = build_analytics_tables(sample_tables())
    products = result["products_clean"]

    assert len(products) == 1
    assert products.loc[0, "product_category_name"] == "Unknown"
