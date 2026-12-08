# Tableau final dashboard build guide

This guide documents the Tableau assets and the current packaged executive workbook. The latest local portfolio workbook contains the **Business Performance Dashboard**, a dedicated **Customer Cohort Retention** worksheet, and supporting worksheets for KPI cards, monthly trends, regional performance, category performance and customer segments. The packaged workbook includes the curated CSV sources listed below. The screenshot in `images/` is a static preview; open the `.twbx` in Tableau Desktop to inspect filters, tooltips and worksheet behaviour.

## Refresh the data

Run:

```bash
PYTHONPATH=. python scripts/build_bi_assets.py
PYTHONPATH=. python scripts/export_customer_cohorts.py
PYTHONPATH=. python scripts/export_tableau_assets.py
```

## Data sources to add in Tableau

Add these CSVs as separate data sources. Do not join them together: each has a different grain.

- `executive_kpi_summary.csv` — one row; KPI cards.
- `regional_performance_tableau.csv` — one row per customer state.
- `category_performance_tableau.csv` — one row per product category.
- `customer_cohort_retention.csv` — one row per cohort month and cohort age.
- Existing: `monthly_sales.csv` and `customer_segment_summary.csv`.

## New worksheets

### Executive KPI cards

Use `executive_kpi_summary.csv`. Create four text sheets, one measure per sheet:

- Delivered orders → `delivered_orders`, number with comma separators.
- Merchandise revenue → `merchandise_revenue_brl`, currency BRL, 2 decimals.
- Unique delivered customers → `unique_delivered_customers`, number with comma separators.
- Average order value → `average_order_value_brl`, currency BRL, 2 decimals.

AOV is merchandise revenue divided by delivered orders; it excludes freight. The four KPI values should be dynamic fields, not manually typed text.

### Regional performance

Use `regional_performance_tableau.csv`.

- Rows: `state`
- Columns: `merchandise_revenue_brl`
- Marks: Bar
- Sort descending by merchandise revenue.
- Tooltip: `orders`, `unique_customers`, `average_review_score`.
- Format revenue as BRL with compact display units.

### Product category performance

Use `category_performance_tableau.csv`.

- Rows: `product_category`
- Columns: `merchandise_revenue_brl`
- Marks: Bar
- Sort descending; show Top 10 by merchandise revenue to keep labels readable.
- Tooltip: `units_sold`, `orders`, `average_item_price_brl`.
- Format monetary measures as BRL.

### Cohort retention heatmap

Use `customer_cohort_retention.csv`.

- Rows: `cohort_month` (discrete month)
- Columns: `cohort_age_month` (discrete integer)
- Marks: Square
- Colour: `retention_rate_pct` (continuous)
- Label/tooltip: `retention_rate_pct`, `active_customers`, `cohort_size`.
- Use a sequential colour scale with a fixed 0–100% range; show percentages.

Cohort age 0 is 100% by definition. Later cells are observed repeat activity. The source extract has immature cohorts at its end, so compare cohorts at equivalent ages and show cohort size.

## Dashboard layout recommendation

Keep the executive dashboard on one screen:

1. Title and subtitle at top: “Olist | E-commerce Performance” and “Commercial performance, customers and retention | Historical dataset”.
2. Four KPI cards in one row.
3. Monthly merchandise revenue and monthly orders in the next row.
4. Regional revenue and Top 10 category revenue side by side.
5. Customer segment distribution and cohort retention heatmap in the final row, or place the heatmap on a dedicated Customer Retention tab if the dashboard becomes too dense.

Use a restrained light background, dark navy titles, one teal accent, consistent padding and minimal gridlines. Use dynamic KPI worksheets rather than static text cards.

## Definitions and caveats

- All monetary values are Brazilian real (BRL).
- Merchandise revenue is item price only; it excludes freight and is not profit.
- AOV = delivered merchandise revenue / delivered orders.
- The cohort table uses first observed purchase month and subsequent months with at least one order; zero-activity months are retained.
- The customer segment CSV uses the Python delivered-order RFM population; do not mix its counts with the separate SQL RFM results.
