# Dimensional model

| Model | Grain | Business key |
|---|---|---|
| fact_order_line | One line per source order | Source system, order ID, line ID |
| fact_payment | One payment attempt | Source system, payment attempt ID |
| fact_return_line | One return line | Source system, return ID, return line ID |
| dim_customer | One version per customer and effective start | Source system, customer ID, effective start |
| dim_product | One version per product and effective start | Source system, product ID, effective start |
| dim_date | One calendar date | Date |
| dim_geography | One governed market | Market code |
| dim_currency | One currency | Currency code |
| dim_sales_channel | One sales channel | Channel code |

Customer segment and product category history use half-open effective intervals. Join facts at event time. Resolve missing versions to a reserved unknown member and repair affected facts when history arrives. Apply Type 1 corrections to display name when the source identifies a spelling correction.

Keep UTC event timestamps and source-local business dates. For each event use the FX quote for its business date and currency into USD. Retain source money, quote and USD money in fixed precision. Missing rates block publication of affected financial measures. Define gross sales over fulfilled lines before discounts. Subtract line discounts and posted merchandise refunds from gross sales to derive net sales. Exclude tax and shipping. Report payment cash movement separately and aggregate before crossing fact grains.

An order line with two payment attempts and two return lines would yield four rows in a direct three-fact join. Aggregate payments and returns independently to the report grain before joining.
