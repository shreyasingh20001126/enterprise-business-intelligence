# Enterprise Business Intelligence & Predictive Analytics Platform

I built this end-to-end business intelligence project using the public Olist Brazilian E-Commerce dataset. I took the work from raw transactional data through Python data preparation, PostgreSQL modelling and SQL analysis to customer analytics, baseline forecasting and a Tableau executive dashboard.

## Project at a glance

My objective was to turn a multi-table e-commerce dataset into a reliable analytical foundation and a set of business-facing views. I designed the transformations around the correct data grain, created reusable analytical tables, evaluated customer behaviour and packaged the results in Tableau.

## Key results

The delivered-order analysis produced the following results:

- **96,478 delivered orders**
- **R$13.22 million** in delivered merchandise revenue (item value; freight excluded)
- **93,358 unique delivered customers**
- **R$137.04 average order value** (merchandise revenue divided by delivered orders)
- **3.12% repeat-customer rate** in the delivered-order customer analysis

These are descriptive results from the Olist dataset, not profit or causal estimates. My separate SQL RFM analysis uses all customers with order history, so its population differs from the delivered-only KPI population.

## What I built

- Built Python ingestion, profiling, cleaning and data-quality checks for the source tables.
- Created grain-safe transformations and an order-level analytical mart, avoiding row multiplication when joining one-to-many tables.
- Loaded six processed analytical tables into PostgreSQL.
- Wrote SQL analyses for order KPIs, monthly trends, category performance, repeat purchasing, delivery and satisfaction, regional performance, RFM segmentation and cohort retention.
- Implemented repeatable SQL execution and automated Python tests (**8 tests passed** in the recorded local run).
- Developed customer RFM segments and compared simple time-aware monthly forecasting baselines.
- Built and packaged a Tableau executive dashboard with KPI cards, monthly trends, regional and category performance, customer segments and cohort retention.

## Tableau executive dashboard

I designed the dashboard to bring the main commercial and customer measures into one executive view.

Open **[Olist_Executive_Dashboard_Portfolio_Final.twbx](Olist_Executive_Dashboard_Portfolio_Final.twbx)** with Tableau Desktop.

The packaged workbook includes embedded Tableau data extracts/CSV sources, including the full **27-state regional performance export**. The earlier workbook, `Olist_Ecommerce_Business_Performance_Dashboard.twbx`, is retained as an earlier version.

![Final Olist e-commerce executive dashboard](images/Business%20Performance%20Dashboard.png)

## Business questions explored

- How did order volume and merchandise revenue change over time?
- Which product categories and customer regions contributed most to commercial performance?
- Where were delivery delays and lower review scores concentrated?
- How did customer cohorts and repeat-purchase patterns behave?
- Which customers were high value, developing or potentially at risk?
- How did simple time-series baselines perform when forecasting monthly merchandise revenue?

## Technical workflow

1. Ingested and profiled the public Olist Brazilian E-Commerce dataset.
2. Validated source tables, keys, missingness and duplicate records.
3. Built cleaned analytical tables and a grain-safe order-level mart in Python.
4. Loaded six processed tables into PostgreSQL.
5. Wrote and ran SQL analyses for KPIs, monthly trends, categories, repeat purchase, delivery, regional performance, RFM and cohorts.
6. Created customer RFM segments and compared simple chronological forecasting baselines.
7. Exported curated datasets and charts for BI reporting.
8. Built the Tableau dashboard and documented analytical assumptions and limitations.

## Technology stack

Python, pandas, NumPy, scikit-learn, PostgreSQL, SQL, matplotlib, pytest, Tableau Desktop and Git.

## Repository structure

- `data/`: local raw and processed data; excluded from Git.
- `docs/`: data dictionary, data-quality findings, methodology and business findings.
- `dashboards/`: dashboard specifications and supporting notes.
- `scripts/`: profiling, transformation, PostgreSQL loading, SQL execution and BI asset generation.
- `sql/`: PostgreSQL analytical queries.
- `src/`: reusable data and analytics modules.
- `tests/`: automated tests.
- `reports/generated/`: local CSV exports, charts and summary outputs; excluded from Git.
- `Olist_Executive_Dashboard_Portfolio_Final.twbx`: packaged Tableau executive dashboard.
- `Olist_Ecommerce_Business_Performance_Dashboard.twbx`: earlier Tableau workbook version.

## Reproducing my workflow

Python 3.10+ is recommended. After downloading and extracting the public Brazilian E-Commerce dataset into `data/raw/`, the pipeline can be reproduced with:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt

PYTHONPATH=. python scripts/profile_data.py
PYTHONPATH=. python scripts/build_analytics.py
PYTHONPATH=. python scripts/load_postgres.py
./scripts/run_sql_analytics.sh
PYTHONPATH=. python -m pytest -q
PYTHONPATH=. python scripts/build_bi_assets.py
PYTHONPATH=. python scripts/export_customer_cohorts.py
PYTHONPATH=. python scripts/export_tableau_assets.py
```

The PostgreSQL loader defaults to a local database named `olist_analytics`. Set `DATABASE_URL` to override the connection. Credentials and populated `.env` files should not be committed.

## Analytical definitions and limitations

- Merchandise revenue is the sum of item `price`; freight is reported separately.
- Recorded payment value is not interchangeable with merchandise revenue.
- I used `customer_unique_id` for cross-order customer analysis.
- I aggregated one-to-many tables before joining them to order-grain data to avoid row multiplication.
- Review IDs repeat across orders in this source extract; I preserved order-review associations.
- RFM segments are relative, rule-based descriptions rather than ground-truth labels.
- Forecast baselines use chronological holdout evaluation and are not production forecasts.
- Olist monetary values are in Brazilian real (BRL), not GBP.
- The dataset has a short observation window and incomplete edge months; these limitations matter when interpreting trends.
- Descriptive patterns do not establish causation.

The source is the public Brazilian E-Commerce Public Dataset by Olist. The dataset licence and terms should be reviewed before redistribution. I have excluded raw customer data and identifiable narratives from this repository.

## Business findings

My [business findings and recommendations report](docs/business_findings_and_recommendations.md) summarises the measured KPI results, customer RFM findings, forecasting comparison, proposed business experiments and analytical limitations.
