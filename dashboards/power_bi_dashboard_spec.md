# Power BI dashboard specification

## Recommended report pages

1. **Executive overview** — revenue, delivered orders, customers, average order value, monthly trend.
2. **Product performance** — category revenue, units sold, category contribution.
3. **Customer insights** — RFM segment distribution, repeat-customer rate, customer value.
4. **Delivery and experience** — delivery duration, delivery delay, review score.
5. **Regional performance** — revenue and order volume by customer state.

## Import these local CSVs

From `reports/generated/`:
- `monthly_sales.csv`
- `customer_segment_summary.csv`
- `customer_rfm.csv`
- `category_performance.csv`
- `regional_performance.csv`
- `monthly_sales_forecast.csv`

For delivery and status visuals, also import `data/processed/order_level_analytics.csv`.

## Suggested DAX measures

Assuming the order-level table is named `order_level_analytics`:

```dax
Total Merchandise Revenue =
SUM(order_level_analytics[item_revenue])

Total Freight Value =
SUM(order_level_analytics[freight_total])

Total Recorded Payments =
SUM(order_level_analytics[payment_total])

Total Orders =
DISTINCTCOUNT(order_level_analytics[order_id])

Delivered Orders =
CALCULATE(
    [Total Orders],
    order_level_analytics[order_status] = "delivered"
)

Unique Customers =
DISTINCTCOUNT(order_level_analytics[customer_unique_id])

Average Order Value =
DIVIDE(
    CALCULATE(
        [Total Merchandise Revenue],
        order_level_analytics[order_status] = "delivered"
    ),
    [Delivered Orders]
)

Average Review Score =
AVERAGE(order_level_analytics[average_review_score])

Average Delivery Delay (Days) =
AVERAGE(order_level_analytics[delivery_delay_days])
```

## Modelling and interpretation notes

- Use a proper calendar/date table related to the order purchase date.
- Keep merchandise revenue, freight and recorded payments as separate measures.
- Filter delivered-order revenue explicitly; do not describe all order statuses as completed sales.
- RFM monetary value is delivered merchandise item price, excluding freight.
- Forecasts are simple baselines evaluated on the final four observed months. Show the holdout metrics and limitations alongside the forecast.
- Olist values are reported in Brazilian real (BRL), not GBP.
- The dataset has a short history and incomplete final months; avoid presenting the baseline forecast as a production planning model.
