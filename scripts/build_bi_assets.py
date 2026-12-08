"""Generate Power BI-ready exports, customer segments and forecast diagnostics."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from src.predictive_analytics import (
    build_customer_rfm,
    build_monthly_sales,
    evaluate_monthly_forecasts,
    forecast_next_months,
)


ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
OUTPUT = ROOT / "reports" / "generated"
CHARTS = OUTPUT / "charts"


def main() -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    CHARTS.mkdir(parents=True, exist_ok=True)

    orders = pd.read_csv(PROCESSED / "order_level_analytics.csv", low_memory=False)
    items = pd.read_csv(PROCESSED / "order_items_enriched.csv", low_memory=False)

    monthly = build_monthly_sales(orders, delivered_only=True)
    evaluation, holdout_predictions = evaluate_monthly_forecasts(monthly)
    best_model = str(evaluation.iloc[0]["model"])
    future = forecast_next_months(monthly, periods=3, method=best_model)
    rfm = build_customer_rfm(orders)

    monthly.to_csv(OUTPUT / "monthly_sales.csv", index=False)
    evaluation.to_csv(OUTPUT / "forecast_model_comparison.csv", index=False)
    holdout_predictions.to_csv(OUTPUT / "forecast_holdout_predictions.csv", index=False)
    future.to_csv(OUTPUT / "monthly_sales_forecast.csv", index=False)
    rfm.to_csv(OUTPUT / "customer_rfm.csv", index=False)

    segment_summary = (
        rfm.groupby("customer_segment", as_index=False)
        .agg(
            customer_count=("customer_unique_id", "nunique"),
            average_recency_days=("recency_days", "mean"),
            average_orders=("frequency", "mean"),
            average_merchandise_value=("monetary_value", "mean"),
        )
        .sort_values("customer_count", ascending=False)
    )
    segment_summary.to_csv(OUTPUT / "customer_segment_summary.csv", index=False)

    delivered_order_ids = set(
        orders.loc[orders["order_status"].eq("delivered"), "order_id"]
    )
    delivered_items = items.loc[items["order_id"].isin(delivered_order_ids)].copy()

    category = (
        delivered_items.assign(product_category_name=delivered_items["product_category_name"].fillna("Unknown"))
        .groupby("product_category_name", as_index=False)
        .agg(
            units_sold=("order_item_id", "count"),
            orders=("order_id", "nunique"),
            merchandise_revenue=("price", "sum"),
            freight_value=("freight_value", "sum"),
        )
        .sort_values("merchandise_revenue", ascending=False)
    )
    category.to_csv(OUTPUT / "category_performance.csv", index=False)

    if "customer_state" in orders:
        region = (
            orders.groupby("customer_state", as_index=False)
            .agg(
                orders=("order_id", "nunique"),
                customers=("customer_unique_id", "nunique"),
                merchandise_revenue=("item_revenue", "sum"),
                freight_value=("freight_total", "sum"),
                average_review_score=("average_review_score", "mean"),
            )
            .sort_values("merchandise_revenue", ascending=False)
        )
        region.to_csv(OUTPUT / "regional_performance.csv", index=False)

    # Monthly trend and future baseline forecast.
    fig, ax = plt.subplots(figsize=(11, 5))
    ax.plot(monthly["order_month"], monthly["merchandise_revenue"], label="Delivered merchandise revenue")
    ax.plot(future["order_month"], future["predicted_merchandise_revenue"],
            marker="o", linestyle="--", label=f"3-month forecast ({best_model})")
    ax.set_title("Monthly delivered merchandise revenue and baseline forecast")
    ax.set_xlabel("Purchase month")
    ax.set_ylabel("Merchandise revenue (BRL)")
    ax.legend()
    fig.tight_layout()
    fig.savefig(CHARTS / "monthly_sales_forecast.png", dpi=160)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 5))
    plot_data = segment_summary.sort_values("customer_count")
    ax.barh(plot_data["customer_segment"], plot_data["customer_count"])
    ax.set_title("Customers by RFM segment")
    ax.set_xlabel("Customers")
    fig.tight_layout()
    fig.savefig(CHARTS / "customer_segments.png", dpi=160)
    plt.close(fig)

    summary = {
        "source_order_rows": int(len(orders)),
        "delivered_orders": int(orders["order_status"].eq("delivered").sum()),
        "monthly_observations": int(len(monthly)),
        "forecast_model_selected_by_holdout_mae": best_model,
        "forecast_evaluation": evaluation.to_dict(orient="records"),
        "forecast_horizon_months": int(len(future)),
        "rfm_customers": int(len(rfm)),
        "customer_segments": segment_summary.to_dict(orient="records"),
        "currency": "BRL",
        "revenue_definition": "sum of item price for delivered orders; freight excluded",
        "limitations": [
            "The source dataset ends with incomplete final months; interpret the latest periods cautiously.",
            "Only a short monthly history is available, so forecasts are baseline demonstrations rather than production forecasts.",
            "RFM scores are relative quintiles within this dataset and are not externally validated customer labels.",
        ],
    }
    (OUTPUT / "analytics_summary.json").write_text(
        json.dumps(summary, indent=2, default=str), encoding="utf-8"
    )

    print("BI assets generated successfully.")
    print(f"Output folder: {OUTPUT}")
    print(f"Monthly observations: {len(monthly)}")
    print(f"Selected baseline: {best_model}")
    print("\nForecast model comparison:")
    print(evaluation.to_string(index=False))
    print("\nCustomer segments:")
    print(segment_summary.to_string(index=False))
    print("\nGenerated files:")
    for path in sorted(OUTPUT.rglob("*")):
        if path.is_file():
            print(f"  {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
