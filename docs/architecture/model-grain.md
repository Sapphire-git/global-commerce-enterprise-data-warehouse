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

## Implemented dbt model rules

Nine external bronze sources read entity Parquet from numeric batch directories.
Staging projects explicit types into views. Intermediate views select the highest
source version for each business key, then break ties by update time, batch ID
and line number. Customer and product intermediates include effective start in
the business key so later source deliveries can extend or correct their history.

Gold tables rebuild over the selected bronze delivery set. This allows the
same order fact to resolve from UNKNOWN to a historical customer version when
the corresponding delivery arrives. Hash keys encode the natural ID and UTC
effective start in microseconds. The latest delivered display name is applied
across history as a Type 1 attribute under the synthetic source convention.
Customer segment and product category remain effective-dated. Geography,
currency and channel dimensions use their governed codes directly. The calendar
spans the minimum and maximum observed fact business dates.

Order lines resolve customer and product at order event time. Return lines
inherit the original order line's analytical attribution. Their monetary
conversion uses the return's own business date and currency. Payment attempts
keep payment grain and use payment-date FX. Conversion rounds each source
amount to USD cents. Missing FX fails a dbt quality check. The current build
writes tables before data tests, so production-style atomic promotion remains
part of the orchestration work.
