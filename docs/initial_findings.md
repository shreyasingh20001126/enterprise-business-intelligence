# Initial analytical findings

This note records the first locally generated results from the Olist dataset. Values below were copied from the successful local run of `scripts/build_bi_assets.py` on 6 December 2026. Re-run the pipeline if source data or methodology changes.

## Monthly revenue forecasting

The pipeline produced 24 monthly observations and compared three baselines on a chronological holdout of the final four months.

| Baseline | MAE (BRL) | RMSE (BRL) | MAPE |
|---|---:|---:|---:|
| Last value | 90,501.23 | 103,890.37 | 10.60% |
| Linear trend | 280,991.19 | 302,835.39 | 32.57% |
| Seasonal naive | 398,146.70 | 405,181.22 | 44.76% |

The last-value baseline had the lowest MAE on this particular holdout and was selected by the pipeline. This means that carrying forward the last observed monthly revenue outperformed the other two simple baselines over these four test months.

**Limitations:** only 24 monthly observations are available, the final dataset months are incomplete, and the holdout contains only four months. These results are an initial benchmark, not evidence of production forecasting performance. Any future model comparison should preserve chronological validation and consider a rolling-origin backtest.

## Customer RFM segmentation

RFM features were calculated using delivered orders. Recency is measured relative to the latest delivered purchase timestamp in the extract. Monetary value is the sum of item price and excludes freight. Each RFM dimension is ranked into relative quintiles.

| Segment | Customers | Average recency (days) | Average orders | Average merchandise value (BRL) |
|---|---:|---:|---:|---:|
| Regular / needs nurturing | 42,092 | 201.38 | 1.02 | 121.07 |
| At-risk previously active | 22,293 | 393.84 | 1.05 | 143.70 |
| Recent new / developing | 14,955 | 90.24 | 1.00 | 139.28 |
| Hibernating one-time | 7,519 | 395.65 | 1.00 | 140.69 |
| High-value active | 6,499 | 90.75 | 1.17 | 274.07 |

The five groups contain 93,358 customers in total. High-value active customers have the highest average merchandise value among the reported segments. The At-risk previously active segment has a relatively high average recency (days since last delivered order).

**Limitations:** segment names are rule-based interpretations of relative quintile scores, not labels supplied by Olist or validated against future customer outcomes. Recency is relative to the final delivered purchase date in this historical extract, not the current date. Do not interpret these segments as current real-world customer status.

## Reproducibility

Generate the outputs locally with:

```bash
PYTHONPATH=. python scripts/build_bi_assets.py
```

The generated CSVs, charts and JSON summary are stored under `reports/generated/` and are excluded from version control. The results above are documented separately so the repository can communicate the current observed findings without committing generated customer-level data.
