"""Reusable customer analytics and baseline monthly sales forecasting."""
from __future__ import annotations

from dataclasses import dataclass
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error


@dataclass(frozen=True)
class ForecastEvaluation:
    model: str
    mae: float
    rmse: float
    mape_pct: float | None
    holdout_periods: int


def build_monthly_sales(
    orders: pd.DataFrame,
    *,
    delivered_only: bool = True,
) -> pd.DataFrame:
    """Aggregate merchandise revenue by purchase month, retaining empty months."""
    required = {"order_purchase_timestamp", "item_revenue", "order_status"}
    missing = required - set(orders.columns)
    if missing:
        raise ValueError(f"Missing columns for monthly sales: {sorted(missing)}")

    frame = orders.copy()
    frame["order_purchase_timestamp"] = pd.to_datetime(
        frame["order_purchase_timestamp"], errors="coerce"
    )
    frame = frame.dropna(subset=["order_purchase_timestamp"])
    if delivered_only:
        frame = frame.loc[frame["order_status"].eq("delivered")]

    if frame.empty:
        raise ValueError("No qualifying orders available for monthly sales analysis")

    frame["order_month"] = frame["order_purchase_timestamp"].dt.to_period("M").dt.to_timestamp()
    monthly = (
        frame.groupby("order_month", as_index=False)
        .agg(
            order_count=("order_id", "nunique") if "order_id" in frame else ("item_revenue", "size"),
            merchandise_revenue=("item_revenue", "sum"),
            unique_customers=("customer_unique_id", "nunique")
            if "customer_unique_id" in frame else ("item_revenue", "size"),
        )
    )
    full_months = pd.date_range(
        monthly["order_month"].min(), monthly["order_month"].max(), freq="MS"
    )
    monthly = monthly.set_index("order_month").reindex(full_months)
    monthly.index.name = "order_month"
    monthly[["order_count", "merchandise_revenue", "unique_customers"]] = (
        monthly[["order_count", "merchandise_revenue", "unique_customers"]].fillna(0)
    )
    return monthly.reset_index()


def _forecast_values(train: pd.Series, periods: int, method: str) -> np.ndarray:
    if method == "last_value":
        return np.repeat(float(train.iloc[-1]), periods)
    if method == "seasonal_naive":
        if len(train) < 12:
            raise ValueError("Seasonal naive forecasting requires at least 12 months")
        return np.array([float(train.iloc[-12 + (i % 12)]) for i in range(periods)])
    if method == "linear_trend":
        x = np.arange(len(train)).reshape(-1, 1)
        future_x = np.arange(len(train), len(train) + periods).reshape(-1, 1)
        model = LinearRegression().fit(x, train.to_numpy(dtype=float))
        return np.maximum(model.predict(future_x), 0.0)
    raise ValueError(f"Unsupported forecasting method: {method}")


def evaluate_monthly_forecasts(
    monthly: pd.DataFrame,
    *,
    holdout_periods: int = 4,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Compare simple baselines on the final time-ordered holdout window."""
    if "merchandise_revenue" not in monthly:
        raise ValueError("monthly must contain merchandise_revenue")
    values = monthly["merchandise_revenue"].astype(float).reset_index(drop=True)
    if len(values) <= max(holdout_periods, 12):
        raise ValueError("Not enough monthly observations for requested holdout")

    train, actual = values.iloc[:-holdout_periods], values.iloc[-holdout_periods:]
    rows = []
    predictions = []
    for method in ("last_value", "seasonal_naive", "linear_trend"):
        pred = _forecast_values(train, holdout_periods, method)
        errors = actual.to_numpy() - pred
        nonzero = actual.to_numpy() != 0
        mape = (
            float(np.mean(np.abs(errors[nonzero] / actual.to_numpy()[nonzero])) * 100)
            if nonzero.any() else None
        )
        rows.append({
            "model": method,
            "mae": float(mean_absolute_error(actual, pred)),
            "rmse": float(np.sqrt(mean_squared_error(actual, pred))),
            "mape_pct": mape,
            "holdout_periods": holdout_periods,
        })
        for i, prediction in enumerate(pred):
            predictions.append({
                "order_month": monthly.iloc[len(train) + i]["order_month"],
                "model": method,
                "actual_revenue": float(actual.iloc[i]),
                "predicted_revenue": float(prediction),
            })
    return pd.DataFrame(rows).sort_values("mae").reset_index(drop=True), pd.DataFrame(predictions)


def forecast_next_months(
    monthly: pd.DataFrame,
    *,
    periods: int = 3,
    method: str = "seasonal_naive",
) -> pd.DataFrame:
    """Forecast future monthly merchandise revenue using a selected baseline."""
    values = monthly["merchandise_revenue"].astype(float).reset_index(drop=True)
    if len(values) < 12:
        raise ValueError("At least 12 monthly observations are required")
    forecast = _forecast_values(values, periods, method)
    last_month = pd.to_datetime(monthly["order_month"]).max().to_period("M")
    future_months = pd.period_range(last_month + 1, periods=periods, freq="M").to_timestamp()
    return pd.DataFrame({
        "order_month": future_months,
        "predicted_merchandise_revenue": forecast,
        "model": method,
    })


def build_customer_rfm(
    orders: pd.DataFrame,
) -> pd.DataFrame:
    """Create customer RFM features from delivered orders only."""
    required = {
        "customer_unique_id", "order_id", "order_purchase_timestamp",
        "item_revenue", "order_status",
    }
    missing = required - set(orders.columns)
    if missing:
        raise ValueError(f"Missing columns for RFM analysis: {sorted(missing)}")

    frame = orders.loc[orders["order_status"].eq("delivered")].copy()
    frame["order_purchase_timestamp"] = pd.to_datetime(
        frame["order_purchase_timestamp"], errors="coerce"
    )
    frame = frame.dropna(subset=["customer_unique_id", "order_purchase_timestamp"])
    if frame.empty:
        raise ValueError("No delivered customer orders available for RFM analysis")

    snapshot = frame["order_purchase_timestamp"].max().normalize()
    rfm = (
        frame.groupby("customer_unique_id")
        .agg(
            last_order_at=("order_purchase_timestamp", "max"),
            frequency=("order_id", "nunique"),
            monetary_value=("item_revenue", "sum"),
        )
        .reset_index()
    )
    rfm["recency_days"] = (snapshot - rfm["last_order_at"].dt.normalize()).dt.days
    # Rank-based quintiles handle ties and small samples more robustly than qcut.
    rfm["recency_score"] = pd.qcut(
        rfm["recency_days"].rank(method="first", ascending=False),
        5, labels=[1, 2, 3, 4, 5],
    ).astype(int)
    rfm["frequency_score"] = pd.qcut(
        rfm["frequency"].rank(method="first"),
        5, labels=[1, 2, 3, 4, 5],
    ).astype(int)
    rfm["monetary_score"] = pd.qcut(
        rfm["monetary_value"].rank(method="first"),
        5, labels=[1, 2, 3, 4, 5],
    ).astype(int)

    def segment(row: pd.Series) -> str:
        if row.recency_score >= 4 and row.frequency_score >= 4 and row.monetary_score >= 4:
            return "High-value active"
        if row.recency_score >= 4 and row.frequency_score <= 2:
            return "Recent new / developing"
        if row.recency_score <= 2 and row.frequency_score >= 3:
            return "At-risk previously active"
        if row.frequency_score == 1 and row.recency_score <= 2:
            return "Hibernating one-time"
        return "Regular / needs nurturing"

    rfm["customer_segment"] = rfm.apply(segment, axis=1)
    return rfm.sort_values(["monetary_value", "frequency"], ascending=False).reset_index(drop=True)
