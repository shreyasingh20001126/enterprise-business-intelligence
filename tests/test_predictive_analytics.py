import pandas as pd
import pytest

from src.predictive_analytics import (
    build_customer_rfm,
    build_monthly_sales,
    evaluate_monthly_forecasts,
    forecast_next_months,
)


def sample_orders():
    dates = pd.date_range("2022-01-01", periods=18, freq="MS")
    rows = []
    for i, date in enumerate(dates):
        rows.append({
            "order_id": f"o{i}",
            "customer_unique_id": f"c{i % 6}",
            "order_purchase_timestamp": date,
            "order_status": "delivered",
            "item_revenue": 100.0 + i * 10,
        })
    return pd.DataFrame(rows)


def test_monthly_sales_and_forecast_shapes():
    monthly = build_monthly_sales(sample_orders())
    assert len(monthly) == 18
    assert monthly["order_count"].sum() == 18
    evaluation, holdout = evaluate_monthly_forecasts(monthly, holdout_periods=3)
    assert set(evaluation["model"]) == {"last_value", "seasonal_naive", "linear_trend"}
    assert len(holdout) == 9
    future = forecast_next_months(monthly, periods=3)
    assert len(future) == 3
    assert future["predicted_merchandise_revenue"].ge(0).all()


def test_rfm_returns_one_row_per_delivered_customer():
    orders = sample_orders()
    rfm = build_customer_rfm(orders)
    assert rfm["customer_unique_id"].nunique() == 6
    assert rfm["customer_segment"].notna().all()


def test_monthly_sales_can_filter_to_delivered_orders():
    orders = sample_orders()
    orders.loc[0, "order_status"] = "canceled"
    monthly = build_monthly_sales(orders, delivered_only=True)
    assert monthly["order_count"].sum() == 17


def test_forecasting_rejects_short_history():
    monthly = pd.DataFrame({
        "order_month": pd.date_range("2024-01-01", periods=5, freq="MS"),
        "merchandise_revenue": [1, 2, 3, 4, 5],
    })
    with pytest.raises(ValueError):
        evaluate_monthly_forecasts(monthly)
