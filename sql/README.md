# SQL analytics

These analytical queries use PostgreSQL-compatible SQL and the processed CSV outputs created by `scripts/build_analytics.py`.

## Expected tables

Load the following processed files into a SQL database using these table names:

- `order_level_analytics.csv` → `order_level_analytics`
- `order_items_enriched.csv` → `order_items_enriched`

The source CSVs remain unchanged in `data/raw/`. The generated files in `data/processed/` are local and excluded from Git.

## Query guide

| File | Analysis | Grain |
|---|---|---|
| 01_order_kpis.sql | Order status KPIs | Order status |
| 02_monthly_sales_trends.sql | Monthly sales and order trends | Month |
| 03_category_performance.sql | Product category performance | Category / item |
| 04_customer_repeat_purchase.sql | One-time vs repeat customer behaviour | Customer |
| 05_delivery_and_satisfaction.sql | Delivery and review performance | Order status |
| 06_regional_performance.sql | State-level commercial performance | Customer state |

## Metric definitions

- **Merchandise revenue:** sum of item `price`; excludes freight.
- **Freight value:** sum of item `freight_value`; reported separately.
- **Recorded payment value:** sum of payment records; not treated as interchangeable with merchandise revenue.
- **Repeat customer:** a `customer_unique_id` with more than one distinct order in the available dataset.
- **Delivery delay:** delivered customer timestamp minus estimated delivery timestamp. Positive values indicate delivery after the estimate.
- **Average review score:** order-level average of review scores associated with that order.

## Important modelling rules

- Aggregate one-to-many tables before joining them to order-grain data.
- Use `customer_unique_id` for cross-order customer analysis, not `customer_id`.
- Use the item-grain table for category performance and the order-grain mart for order/customer/region performance.
- Review IDs repeat across orders in this source extract. Order-level review metrics use order-review associations; distinct review counts should use distinct `review_id` values.
- Filter or segment order statuses deliberately. Do not silently interpret every order as completed revenue.
- These queries use PostgreSQL syntax (`DATE_TRUNC`, `FILTER`, casts). Adapt syntax if using another database.
