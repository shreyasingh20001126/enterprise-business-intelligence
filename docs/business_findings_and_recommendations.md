# Business findings and recommendations

## Executive summary

This project analyses the public Olist Brazilian E-Commerce dataset to demonstrate an end-to-end business intelligence workflow. The analysis combines order-level KPIs, customer segmentation, SQL reporting, descriptive trends and simple monthly revenue forecasting.

The current evidence points to three practical themes:

1. Merchandise revenue and freight should be monitored separately so commercial performance is not overstated or confused with cash collected.
2. The customer base contains a large group classified as regular / needs nurturing, alongside a sizeable at-risk group. These segments provide a basis for testing differentiated retention activity.
3. A simple last-value forecasting baseline performed best among the three tested baselines on the available four-month holdout, but the short and incomplete time series is not sufficient for production planning.

All monetary values in this report are Brazilian real (BRL). Merchandise revenue means the sum of item price and excludes freight. It is not profit: the dataset does not provide the cost information needed to calculate gross or net profit.

## 1. Commercial performance

The initial order KPI run reported 96,478 delivered orders. Across the delivered-order analysis, merchandise revenue was approximately R$13.22 million, freight value approximately R$2.20 million, and recorded payment value approximately R$15.42 million.

These are distinct measures:
- Merchandise revenue is the sum of item prices.
- Freight is reported separately.
- Recorded payment value comes from payment records and should not be treated as merchandise revenue or profit.

### Business interpretation

The scale of freight relative to merchandise revenue makes delivery economics worth monitoring alongside sales. However, this dataset does not establish who bears the freight cost or the retailer's actual shipping expense. The figures should therefore be treated as recorded transaction values, not a margin calculation.

### Recommendations

- Track merchandise revenue, freight value and recorded payment value as separate KPIs.
- Add contribution-margin analysis only when product cost, discounts, refunds and the relevant shipping-cost fields are available.
- Monitor order status alongside commercial KPIs so cancelled, unavailable and incomplete orders are not silently counted as completed sales.

## 2. Customer segmentation

RFM features were calculated from delivered orders. Recency is measured relative to the latest delivered purchase timestamp in the dataset extract; frequency is the number of distinct delivered orders; monetary value is merchandise item price excluding freight. Each dimension is ranked into relative quintiles and mapped to descriptive, rule-based segment names.

| Segment | Customers | Average recency (days) | Average orders | Average merchandise value (BRL) |
|---|---:|---:|---:|---:|
| Regular / needs nurturing | 42,092 | 201.38 | 1.02 | 121.07 |
| At-risk previously active | 22,293 | 393.84 | 1.05 | 143.70 |
| Recent new / developing | 14,955 | 90.24 | 1.00 | 139.28 |
| Hibernating one-time | 7,519 | 395.65 | 1.00 | 140.69 |
| High-value active | 6,499 | 90.75 | 1.17 | 274.07 |

The five segments contain 93,358 customers. The largest is Regular / needs nurturing, with 42,092 customers. High-value active customers have the highest average merchandise value (R$274.07) and the highest average order frequency (1.17) among the listed segments. At-risk previously active customers have average recency of 393.84 days.

### Business interpretation

The segment distribution suggests that retention and repeat purchasing deserve attention. The high-value active group is comparatively small but has the highest average merchandise value. The at-risk group is a potential audience for re-engagement experiments.

### Recommendations

- Test a low-cost second-purchase journey for customers in the large Regular / needs nurturing segment.
- Test targeted, non-intrusive re-engagement for the At-risk previously active segment; measure incremental repeat purchase against a holdout group before scaling.
- Consider service or loyalty experiments for High-value active customers, while measuring retention and contribution rather than assuming discounts are beneficial.
- Track campaign outcomes using repeat-purchase rate, time to next order and merchandise value per customer.

These are proposed experiments, not proven causal effects. Segment names are rule-based interpretations of relative quintiles, not labels supplied by Olist or validated against future customer outcomes. Recency is relative to the historical extract, not the current date.

## 3. Monthly revenue forecasting

The pipeline produced 24 monthly observations and compared three simple baselines using a chronological holdout of the final four months.

| Baseline | MAE (BRL) | RMSE (BRL) | MAPE |
|---|---:|---:|---:|
| Last value | 90,501.23 | 103,890.37 | 10.60% |
| Linear trend | 280,991.19 | 302,835.39 | 32.57% |
| Seasonal naive | 398,146.70 | 405,181.22 | 44.76% |

The last-value baseline had the lowest MAE on this particular holdout and was selected by the pipeline. In this test window, carrying forward the last observed month's revenue outperformed the linear-trend and seasonal-naive alternatives.

### Recommendations

- Retain the last-value model as a transparent benchmark, not as a production forecast.
- Evaluate future candidates with rolling-origin time-series validation and compare against the same benchmark.
- Investigate the incomplete edge months and the short history before using the forecast for inventory, staffing or financial commitments.
- Report forecast errors alongside predictions so decision-makers can see uncertainty.

The dataset contains only 24 monthly observations, its final months are incomplete, and the holdout contains only four months. The reported MAPE is a holdout result for this extract, not a guarantee of future accuracy.

## 4. Operational and product analysis

The repository includes SQL analyses for product-category performance, regional performance, delivery and satisfaction, repeat purchasing and cohort retention. These queries were executed successfully in the recorded local run.

The numeric outputs for category rankings, regional rankings, repeat-purchase rates, delivery delays and cohort retention are not reproduced in this report because the current checked-in evidence does not include those result tables. No category or region is therefore named as a top or bottom performer here.

### Recommended next analysis

- Identify categories and regions with high merchandise revenue, order volume and freight value, then compare average order value and delivery performance.
- Examine delivery delay and review-score patterns together, while avoiding causal claims.
- Quantify repeat-purchase rates and cohort retention by cohort age; account for the dataset's limited observation window.
- Prioritise follow-up investigation where multiple indicators point to the same operational issue.

## 5. Data and modelling limitations

- The source is a historical Brazilian e-commerce dataset, not a live business feed.
- Monetary values are in BRL.
- Merchandise revenue is item price only; it is not profit.
- Recorded payment value is a separate measure.
- RFM segments are relative, rule-based descriptions rather than ground-truth customer labels.
- RFM recency is measured relative to the latest delivered purchase date in the extract, not today's date.
- Forecasting uses 24 monthly observations and a four-month holdout; incomplete edge months limit interpretation.
- Review IDs can repeat across orders, so review analysis preserves order-review associations.
- Descriptive associations do not establish causation.
- Customer-level generated outputs are excluded from version control; raw data should not be committed.

## Conclusion

The project demonstrates a reproducible path from transactional source data to curated analytical tables, PostgreSQL reporting, customer segmentation, baseline forecasting and a Tableau dashboard. The strongest current business opportunities to investigate are customer retention, clear separation of commercial KPIs, and more robust forecasting validation. The proposed actions should be treated as testable hypotheses and evaluated with additional operational data and controlled experiments before business rollout.
