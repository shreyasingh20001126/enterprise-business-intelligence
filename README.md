# Enterprise Business Intelligence & Predictive Analytics

An end-to-end portfolio project exploring how an e-commerce business can turn transactional data into actionable commercial decisions.

## Project status

**Scaffold / implementation in progress.** This repository currently contains the project plan and starter environment. Analysis results, dashboards, model metrics and business recommendations will be added only after they have been implemented and validated.

## Business questions

- How are orders, revenue and payment values changing over time?
- Which product categories and sellers contribute most to commercial performance?
- Where are delivery delays and customer dissatisfaction concentrated?
- How do customer cohorts behave over time?
- Can customer value segments and demand forecasts support better decisions?

## Planned technical workflow

1. Ingest and profile the public Olist Brazilian E-Commerce dataset.
2. Validate source tables, keys, missingness and duplicate records.
3. Build analytical transformations and documented SQL models.
4. Develop customer, order, product, seller and delivery KPIs.
5. Perform cohort, RFM and exploratory statistical analysis.
6. Evaluate a time-aware forecasting baseline.
7. Publish an interactive BI dashboard and an executive findings report.

## Planned stack

Python, pandas, NumPy, SQL, scikit-learn, Power BI (DAX), dbt (where the local adapter is available), pytest and Git.

## Repository layout

- `data/`: local data only; raw downloaded files are not committed.
- `docs/`: data dictionary, architecture and decision log.
- `notebooks/`: exploratory analysis.
- `sql/`: analytical SQL.
- `src/`: reusable Python modules.
- `tests/`: automated checks.
- `reports/`: generated outputs and business findings.
- `dashboards/`: BI assets and documentation.

## Data

The planned source is the public **Brazilian E-Commerce Public Dataset by Olist**. Obtain it from its official Kaggle dataset page and review its licence/terms before use. Do not commit personal data or large raw data files.

## Getting started

Python 3.10+ is recommended.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

On Windows, activate with `.venv\\Scripts\\activate`.

## Reproducibility and responsible analysis

- Keep raw data outside version control.
- Record dataset version and preparation steps.
- Avoid target leakage in forecasting and predictive tasks.
- Use time-based validation for time-dependent predictions.
- Distinguish descriptive association from causal claims.
- Document assumptions, limitations and metric definitions.

## Learning notes

A companion interview guide will explain the data model, SQL, KPI definitions, analytical choices, model evaluation and dashboard design. The project is intended to be understood and defended, not merely displayed.
