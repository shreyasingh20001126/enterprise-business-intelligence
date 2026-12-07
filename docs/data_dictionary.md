# Olist dataset: initial table guide

The project expects the public Olist Brazilian E-Commerce dataset CSV files.

| Local filename | Logical table | Grain |
|---|---|---|
| olist_orders_dataset.csv | orders | One row per order |
| olist_customers_dataset.csv | customers | One row per customer/order customer record |
| olist_order_items_dataset.csv | items | One row per order item |
| olist_order_payments_dataset.csv | payments | One row per payment instalment |
| olist_products_dataset.csv | products | One row per product |
| olist_order_reviews_dataset.csv | reviews | One row per order-review association |

Important modelling notes:
- An order can contain multiple items and multiple payment rows.
- Aggregate item and payment tables to order grain before joining both to orders. Otherwise, joins can multiply rows and inflate totals.
- Customer IDs in the orders table represent customer-order records; customer_unique_id is the cross-order customer identifier.
- Review rows may not be one-to-one with orders. In this extract, `review_id` can repeat across orders; use the composite (`order_id`, `review_id`) as the row-level business key and preserve each order-review association.
- Confirm actual column names and missingness from the downloaded dataset before building further models.
