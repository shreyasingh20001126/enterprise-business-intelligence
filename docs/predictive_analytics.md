# Predictive analytics and customer segmentation

## Monthly sales forecasting

The project forecasts monthly delivered merchandise revenue (sum of item price, excluding freight). The time series is evaluated using a chronological holdout consisting of the final four observed months. Three transparent baselines are compared:

- Last observed month carried forward.
- Seasonal naive: same month in the previous year.
- Linear trend regression on the time index.

Models are compared with MAE and RMSE; MAPE is included only for non-zero actual months. The selected model is the one with the lowest holdout MAE. This is a baseline exercise, not a production-ready forecasting system: the Olist data contains a relatively short monthly history and incomplete edge months.

## Customer RFM

RFM is calculated from delivered orders:
- **Recency:** days since the customer's latest delivered purchase, measured at the latest delivered purchase date in the extract.
- **Frequency:** number of distinct delivered orders.
- **Monetary:** sum of item price, excluding freight.

Each dimension is ranked into five relative quintiles. The resulting segments are descriptive labels derived from this dataset, not ground-truth customer types.

## Generated BI assets

Run:

```bash
PYTHONPATH=. python scripts/build_bi_assets.py
```

Outputs are written to `reports/generated/` and excluded from Git. They include CSV exports for Power BI, forecast diagnostics, customer segments, charts and a JSON summary.
