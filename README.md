# Enterprise Business Intelligence & Predictive Analytics

An end-to-end portfolio project showing how an e-commerce business can turn transactional data into commercial insights using Python, PostgreSQL, SQL analytics, customer segmentation, baseline forecasting and Tableau.

## Project overview

This project uses the public Olist Brazilian E-Commerce dataset to build an analytics workflow from raw transactional data to curated analytical tables, SQL reporting, customer insights, simple forecasting and an interactive Tableau dashboard.

## Verified headline results

The locally validated delivered-order analysis reports:
- **96,478 delivered orders**
- **R$13.22 million** in delivered merchandise revenue (item value; freight excluded)
- **93,358 unique delivered customers**
- **R$137.04 average order value** (merchandise revenue divided by delivered orders)
- **3.12% repeat-customer rate** in the delivered-order customer analysis

These are descriptive results from the Olist dataset, not profit or causal estimates. The separate SQL RFM query covers all customers with order history, so its population differs from the delivered-only KPI population.

## Implementation status

Implemented and locally verified:
- Olist data ingestion, profiling and data-quality audits.
- Grain-safe Python transformations and an order-level analytics mart.
- Six processed analytical tables loaded into PostgreSQL.
- Eight SQL analyses covering order KPIs, monthly trends, category performance, repeat purchasing, delivery and satisfaction, regional performance, RFM segmentation and cohort retention.
- Repeatable SQL execution and Python tests (**8 tests passed** in the recorded local run).
- Baseline monthly forecasting and customer RFM segmentation.
- Tableau packaged workbook with four dashboard views:
  1. Monthly merchandise revenue trend.
  2. Monthly order volume trend.
  3. Monthly unique customer trend.
  4. Customer segment distribution.

The committed workbook is `Olist_Ecommerce_Business_Performance_Dashboard.twbx` in the repository root. Additional Tableau-ready datasets are generated locally for executive KPIs, regional performance, category performance and cohort retention; they are not yet represented as additional native worksheets in the committed workbook. A later locally packaged Tableau version includes the full 27-state regional export, but that newer binary is not yet committed here.

## Tableau dashboard

Open `Olist_Ecommerce_Business_Performance_Dashboard.twbx` with Tableau Desktop.

![Olist e-commerce business performance dashboard](images/tableau-dashboard-preview.jpg)

The workbook was created using generated CSV outputs in `reports/generated/`. These generated files are excluded from Git, while the baseline packaged workbook is committed to the repository. To refresh the supporting datasets after updating PostgreSQL, run `PYTHONPATH=. python scripts/build_bi_assets.py`, `PYTHONPATH=. python scripts/export_customer_cohorts.py` and `PYTHONPATH=. python scripts/export_tableau_assets.py`. The Tableau-ready exports include `executive_kpi_summary.csv`, `regional_performance_tableau.csv`, `category_performance_tableau.csv` and `customer_cohort_retention.csv`. Tableau Public workbooks and their data may be publicly accessible: do not publish the workbook or underlying data unless you are comfortable with that exposure.

## Business questions

- How do order volume and merchandise revenue change over time?
- Which product categories and customer regions contribute most to commercial performance?
- Where are delivery delays and lower review scores concentrated?
- How do customer cohorts and repeat-purchase patterns behave?
- Which customers are high value, developing or potentially at risk?
- How do simple time-series baselines perform when forecasting monthly merchandise revenue?

## Technical workflow

1. Ingest and profile the public Olist Brazilian E-Commerce dataset.
2. Validate source tables, keys, missingness and duplicate records.
3. Build cleaned analytical tables and a grain-safe order-level mart in Python.
4. Load six processed tables into PostgreSQL.
5. Run SQL analyses for KPIs, monthly trends, categories, repeat purchase, delivery, regional performance, RFM and cohorts.
6. Generate customer RFM segments and compare simple time-aware forecasting baselines.
7. Export curated CSVs and charts for BI reporting.
8. Present the results in Tableau, documenting assumptions and limitations.

## Technology stack

Python, pandas, NumPy, scikit-learn, PostgreSQL, SQL, matplotlib, pytest, Tableau Desktop and Git.

## Repository structure

- `data/`: local raw and processed data; excluded from Git.
- `docs/`: data dictionary, data-quality findings and analytical methodology.
- `dashboards/`: dashboard specifications and supporting notes.
- `scripts/`: profiling, transformation, PostgreSQL loading, SQL execution and BI asset generation.
- `sql/`: PostgreSQL analytical queries.
- `src/`: reusable data and analytics modules.
- `tests/`: automated tests.
- `reports/generated/`: local CSV exports, charts and summary outputs; excluded from Git.
- `Olist_Ecommerce_Business_Performance_Dashboard.twbx`: committed packaged Tableau workbook.

## Getting started

Python 3.10+ is recommended.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Download and extract the public Brazilian E-Commerce dataset into `data/raw/`, then run:

```bash
PYTHONPATH=. python scripts/profile_data.py
PYTHONPATH=. python scripts/build_analytics.py
PYTHONPATH=. python scripts/load_postgres.py
./scripts/run_sql_analytics.sh
PYTHONPATH=. python -m pytest -q
PYTHONPATH=. python scripts/build_bi_assets.py
PYTHONPATH=. python scripts/export_customer_cohorts.py
PYTHONPATH=. python scripts/export_tableau_assets.py
```

The PostgreSQL loader defaults to a local database named `olist_analytics`. Set `DATABASE_URL` to override the connection. Never commit credentials or a populated `.env` file.

## Analytical definitions and limitations

- Merchandise revenue is the sum of item `price`; freight is reported separately.
- Recorded payment value is not interchangeable with merchandise revenue.
- Use `customer_unique_id` for cross-order customer analysis.
- Aggregate one-to-many tables before joining them to order-grain data to avoid row multiplication.
- Review IDs repeat across orders in this source extract; preserve order-review associations.
- RFM segments are relative, rule-based descriptions rather than ground-truth labels.
- Forecast baselines use chronological holdout evaluation and are not production forecasts.
- Olist monetary values are in Brazilian real (BRL), not GBP.
- The dataset has a short observation window and incomplete edge months; note these limitations when interpreting trends.
- Descriptive patterns do not establish causation.

The source is the public Brazilian E-Commerce Public Dataset by Olist. Review the dataset licence and terms before redistribution. Do not commit raw customer data or identifiable narratives.

## Business findings and recommendations

See [the business findings and recommendations report](docs/business_findings_and_recommendations.md) for the measured KPI results, customer RFM findings, forecasting comparison, proposed business experiments and analytical limitations.

## Interview preparation

Be ready to explain the data grain, join fan-out prevention, KPI definitions, SQL design, RFM assumptions, time-based forecast validation and the decisions behind the Tableau dashboard.
