# SQL analytics

These analytical queries use PostgreSQL-compatible SQL and the processed CSV outputs created by `scripts/build_analytics.py`. Load the six outputs with `scripts/load_postgres.py` before running them.

## Expected tables

- `orders_clean`
- `customers_clean`
- `products_clean`
- `order_items_enriched`
- `order_reviews_clean`
- `order_level_analytics`

## Query guide

| File | Analysis | Grain |
|---|---|---|
| 01_order_kpis.sql | Order status KPIs | Order status |
| 02_monthly_sales_trends.sql | Monthly sales and order trends | Month |
| 03_category_performance.sql | Product category performance | Category / item |
| 04_customer_repeat_purchase.sql | One-time vs repeat customer behaviour | Customer population |
| 05_delivery_and_satisfaction.sql | Delivery and review performance | Order status |
| 06_regional_performance.sql | State-level commercial performance | Customer state |
| 07_customer_rfm.sql | Recency, frequency and monetary segmentation | Customer |
| 08_customer_cohorts.sql | Monthly cohort retention | Cohort month / age |

## Metric definitions

- **Merchandise revenue:** sum of item `price`; excludes freight. The category and regional performance queries filter to delivered orders.
- **Freight value:** sum of item `freight_value`; reported separately.
- **Recorded payment value:** sum of payment records; not interchangeable with merchandise revenue.
- **Repeat customer:** a `customer_unique_id` with more than one distinct order in the available dataset.
- **Delivery delay:** delivered customer timestamp minus estimated delivery timestamp. Positive values indicate delivery after the estimate.
- **Average review score:** order-level average of review scores associated with that order.
- **RFM recency:** days since the customer's latest observed order, measured relative to the latest purchase timestamp in this dataset extract.
- **RFM monetary value:** merchandise item price only; freight is excluded.
- **Cohort retention:** share of customers in a first-purchase-month cohort with at least one order in a later cohort month.

## Important modelling rules

- Aggregate one-to-many tables before joining them to order-grain data.
- Use `customer_unique_id` for cross-order customer analysis, not `customer_id`.
- Use the item-grain table for category performance and the order-grain mart for order/customer/region performance.
- Review IDs repeat across orders in this source extract. Order-level review metrics use order-review associations; distinct review counts should use distinct `review_id` values.
- Filter or segment order statuses deliberately. Do not silently interpret every order as completed revenue.
- RFM segments are rule-based portfolio analysis, not labels supplied by Olist. Cohort retention is descriptive and bounded by the available observation window.
- These queries use PostgreSQL syntax (`DATE_TRUNC`, `FILTER`, casts, window functions). Adapt syntax if using another database.
