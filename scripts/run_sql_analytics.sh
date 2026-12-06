#!/usr/bin/env bash
set -euo pipefail

DB_NAME="${DB_NAME:-olist_analytics}"
SQL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/sql"

queries=(
  "01_order_kpis.sql"
  "02_monthly_sales_trends.sql"
  "03_category_performance.sql"
  "04_customer_repeat_purchase.sql"
  "05_delivery_and_satisfaction.sql"
  "06_regional_performance.sql"
  "07_customer_rfm.sql"
  "08_customer_cohorts.sql"
)

for query in "${queries[@]}"; do
  echo
  echo "============================================================"
  echo "Running ${query}"
  echo "============================================================"
  psql -X -v ON_ERROR_STOP=1 -P pager=off -d "$DB_NAME" -f "$SQL_DIR/$query"
done

echo
echo "All SQL analytics queries completed successfully."
