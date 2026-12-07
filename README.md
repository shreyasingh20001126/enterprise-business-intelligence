# Enterprise Business Intelligence & Predictive Analytics

An end-to-end portfolio project exploring how an e-commerce business can turn transactional data into actionable commercial decisions using Python, PostgreSQL, SQL analytics, customer segmentation, baseline forecasting and Tableau.

## Project status

Implemented and locally verified:
- Olist data ingestion, profiling and data-quality audits.
- Grain-safe Python transformations and an order-level analytics mart.
- Six processed analytical tables loaded into PostgreSQL.
- Eight SQL analyses covering order KPIs, monthly trends, category performance, repeat purchasing, delivery and satisfaction, regional performance, RFM segmentation and cohort retention.
- Repeatable SQL execution and Python tests (8 tests passed in the recorded local run).
- Baseline monthly forecasting and customer RFM segmentation.
- Tableau workbook with four views: monthly merchandise revenue, monthly order volume, monthly unique customers and customer segment distribution.

The Tableau dashboard was saved locally as a packaged workbook:
`Olist_Ecommerce_Business_Performance_Dashboard.twbx`.

## Tableau dashboard

Open the packaged workbook in Tableau Desktop. It contains a four-view business performance dashboard.

The workbook uses locally generated CSV data from `reports/generated/`. The packaged workbook is stored in the repository root. Do not publish the workbook or its underlying data to a public Tableau profile unless you are comfortable making the included dataset publicly accessible.

## Business questions

- How are orders and merchandise revenue changing over time?
- Which product categories and regions contribute most to commercial performance?
- Where are delivery delays and lower review scores concentrated?
- How do customer cohorts and repeat-purchase patterns behave?
- Which customers are high value, developing or potentially at risk?
- How well do simple time-series baselines forecast monthly merchandise revenue?

## Technical workflow

1. Ingest and profile the public Olist Brazilian E-Commerce dataset.
2. Validate source tables, keys, missingness and duplicate records.
3. Build cleaned analytical tables and a grain-safe order-level mart in Python.
4. Load processed tables into PostgreSQL.
5. Run SQL KPI, category, customer, delivery, regional and cohort analyses.
6. Generate RFM segments and compare simple time-aware forecasting baselines.
7. Export curated CSVs and charts for BI reporting.
8. Build and present an interactive Tableau dashboard with business findings, assumptions and limitations.

## Stack

Python, pandas, NumPy, scikit-learn, PostgreSQL, SQL, matplotlib, pytest, Tableau Desktop and Git.

## Repository layout

- `data/`: local raw and processed data; excluded from Git.
- `docs/`: data dictionary, quality findings and analytical methodology.
- `dashboards/`: dashboard specifications and supporting notes.
- `scripts/`: data profiling, transformation, PostgreSQL loading, SQL execution and BI asset generation.
- `sql/`: PostgreSQL analytical queries.
- `src/`: reusable data and analytics modules.
- `tests/`: automated checks.
- `reports/generated/`: local CSV exports, charts and summary outputs; excluded from Git.
- `Olist_Ecommerce_Business_Performance_Dashboard.twbx`: packaged Tableau workbook.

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
```

The PostgreSQL loader defaults to a local database named `olist_analytics`. Set `DATABASE_URL` to override the connection. Never commit credentials or a populated `.env` file.

## Data and responsible analysis

The source is the public Brazilian E-Commerce Public Dataset by Olist. Review the dataset licence and terms before redistribution. Do not commit raw customer data or identifiable narratives.

- Merchandise revenue is the sum of item `price`; freight is reported separately.
- Recorded payment value is not interchangeable with merchandise revenue.
- Use `customer_unique_id` for cross-order customer analysis.
- Aggregate one-to-many tables before joining them to order-grain data.
- Review IDs repeat across orders in this source extract; preserve order-review associations.
- RFM segments are relative, rule-based descriptions rather than ground-truth labels.
- Forecast baselines use chronological holdout evaluation and are not production forecasts.
- Olist monetary values are in Brazilian real (BRL), not GBP.
- The dataset has a short observation window and incomplete edge months; state these limitations in any presentation.
- Distinguish descriptive association from causal claims and document assumptions.

## Learning and interview preparation

The project is intended to be understood and defended, not merely displayed. Explain the data grain, join fan-out prevention, KPI definitions, time-based model validation, segmentation assumptions and dashboard decisions.
