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

## 4. Regional performance

The SQL regional analysis groups orders by customer state. São Paulo (SP) is the largest market in the output, with 41,746 orders, 40,302 unique customers and approximately R$5.20 million in merchandise revenue. Rio de Janeiro (RJ) follows with 12,852 orders and approximately R$1.82 million in merchandise revenue. Minas Gerais (MG) records 11,635 orders and approximately R$1.59 million in merchandise revenue.

| State | Orders | Unique customers | Merchandise revenue (BRL) | Average review score |
|---|---:|---:|---:|---:|
| SP | 41,746 | 40,302 | 5,202,955.05 | 4.17 |
| RJ | 12,852 | 12,384 | 1,824,092.67 | 3.88 |
| MG | 11,635 | 11,259 | 1,585,308.03 | 4.14 |
| RS | 5,466 | 5,277 | 750,304.02 | 4.13 |
| PR | 5,045 | 4,882 | 683,083.76 | 4.18 |

### Business interpretation and recommendations

- SP is the largest market in this extract by orders and merchandise revenue; it is a sensible starting point for understanding the current sales mix.
- RJ has a lower average review score (3.88) than SP (4.17). Investigate delivery, product category and seller mix before attributing the difference to a particular cause.
- Compare freight value and delivery performance by state before making regional fulfilment or pricing decisions.
- Smaller-state averages should be interpreted alongside their much smaller order counts.

## 5. Delivery and customer satisfaction

For delivered orders, the SQL output reports 96,478 orders, 96,470 with an observed delivery timestamp, an average delivery duration of 12.56 days, an average delivery delay of -11.18 days and an average review score of 4.16. A negative delay means the delivered timestamp was earlier than the estimated delivery timestamp on average.

The output also reports lower average review scores for some non-delivered statuses, including unavailable (1.53), processing (1.27) and invoiced (1.64). These status groups are much smaller than the delivered group and should not be compared as if they were equivalent completed-order populations.

### Recommendations

- Track delivery duration and delivery delay separately; one measures elapsed time while the other compares actual delivery with the estimate.
- Investigate unavailable and cancelled orders as distinct operational journeys, rather than mixing them into delivered-order performance.
- For regional service improvement, examine state-level delivery and review distributions before choosing an intervention.

## 6. SQL customer RFM and cohort retention

The SQL RFM query segments 96,096 customers using all available order history in `order_level_analytics`. Unlike the Python RFM pipeline, the SQL query does not filter to delivered orders. Both approaches use relative quintile ranks, but their populations and implementation details differ, so their segment counts and averages are not directly comparable.

| SQL RFM segment | Customers | Average recency (days) | Average orders | Average merchandise value (BRL) |
|---|---:|---:|---:|---:|
| Regular / needs nurturing | 35,255 | 280.0 | 1.03 | 104.99 |
| At-risk previously active | 22,420 | 444.4 | 1.05 | 214.25 |
| High-value active | 15,594 | 140.6 | 1.08 | 274.46 |
| Recent new / developing | 14,880 | 138.9 | 1.00 | 39.61 |
| Hibernating one-time | 7,947 | 451.9 | 1.00 | 27.38 |

The updated SQL cohort query returned 327 cohort-month/age rows. It defines each customer's cohort as their first observed purchase month and counts distinct customers with at least one order in each later calendar month. The query now generates a complete age grid for each cohort through its last observable month, including months with zero active customers.

The results show very low observed repeat activity. For example, the August 2017 cohort contained 4,184 customers; 29 were active again one month later (0.69%), 14 at age two months (0.33%), and 11 at age three months (0.26%). The October 2016 cohort contained 321 customers; one customer was active at age six months (0.31%), and two were active at each of ages 19 and 20 months (0.62%). These examples are descriptive, and cohorts differ in the amount of follow-up time available. The September 2016 cohort is especially small (four customers), while cohorts near the end of the dataset are immature.

The complete grid makes zero-activity months visible rather than omitting them. Interpret these rates as observed repeat purchasing in this historical extract, not as a forecast or a causal measure of customer loyalty. The very low rates also warrant checking the customer identifier and cohort definitions before using the metric for operational decisions.

### Recommendations

- Use the complete cohort-age grid for a retention heatmap, displaying cohort size and follow-up age alongside percentages.
- Compare like-for-like cohort ages and exclude immature cohorts from long-term comparisons.
- Validate the customer identifier, cohort assignment and repeat-order definition against the source tables before setting a retention target.
- Keep SQL and Python RFM definitions explicit in the dashboard and documentation; select one canonical definition if the segments are to be used operationally.
- Test retention interventions with a holdout group rather than assuming the descriptive cohort pattern identifies a cause.

## 7. Product-category performance and repeat purchasing

The delivered-order category analysis covers 74 product categories. The leading categories by merchandise revenue in the Tableau export (and the aligned delivered-only SQL analysis) are:

| Category (source label) | Units sold | Orders containing category | Merchandise revenue (BRL) |
|---|---:|---:|---:|
| beleza_saude | 9,465 | 8,647 | 1,233,131.72 |
| relogios_presentes | 5,859 | 5,495 | 1,166,176.98 |
| cama_mesa_banho | 10,953 | 9,272 | 1,023,434.76 |
| esporte_lazer | 8,431 | 7,530 | 954,852.55 |
| informatica_acessorios | 7,644 | 6,530 | 888,724.61 |

These are item-level merchandise sales aggregates, not category profit or margin. Categories differ in units, average item price, fulfilment and freight; revenue alone should not determine assortment decisions.

The repeat-purchase query reports 96,096 customers, of whom 93,099 are one-time customers and 2,997 are repeat customers. The repeat-customer rate is 3.12%, and average orders per customer is 1.035. Average lifetime merchandise revenue is R$141.44 per customer in this SQL population. This SQL calculation uses the order-level analysis population and should be interpreted alongside the cohort and RFM definitions rather than treated as a live retention metric.

### Recommendations

- Prioritise category review using revenue, units sold, average item price and freight together; investigate cost and margin data before changing assortment.
- Validate the low observed repeat-customer rate against the customer identifier, source coverage and order definition before using it as a target.
- Investigate state and category patterns jointly, but avoid causal conclusions from descriptive aggregates alone.

## 8. Data and modelling limitations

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
