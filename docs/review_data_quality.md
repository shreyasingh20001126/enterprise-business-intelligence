# Olist review data-quality investigation

## Source profile

The source review extract contains 99,224 rows and 98,410 distinct `review_id` values. There are 814 rows beyond the first occurrence of each review ID, spread across 789 repeated-ID groups:

- 764 groups contain two rows.
- 25 groups contain three rows.
- Every repeated-ID group is associated with multiple `order_id` values (two or three).
- Within each repeated-ID group, the review score, title, message, creation date and answer timestamp are consistent.

## Interpretation and analytical grain

The source file is not unique at the `review_id` grain. It contains review information associated with more than one order. Do not describe `review_id` as a unique primary key for this extract, and do not silently remove repeated rows from the raw data.

Two distinct analytical questions require explicit grains:

1. **Order-associated review analysis:** retain the order-to-review associations and use one row per source association (subject to validating the order/review pair). This supports questions about the share of orders with ratings and order-level satisfaction.
2. **Distinct review analysis:** count each `review_id` once. This avoids counting repeated review information multiple times when measuring distinct review records.

The correct grain depends on the metric. State the grain in SQL, dashboard labels and documentation. Preserve the raw source unchanged.

## Follow-up validation

Before building final review marts, validate uniqueness of the composite `(order_id, review_id)` pair, inspect any repeated pairs, and confirm how review records join to orders. Do not infer a causal explanation for why a review ID is linked to multiple orders from this extract alone.
