# Business metrics

| Model | Grain and logical key | Dependencies | Reporting use and main risk |
|---|---|---|---|
| mart_sales_performance | Month, market, channel, currency | Order and return facts, geography | Compare market and channel revenue. Summing currency-local values across currencies is invalid. |
| mart_financial_performance | Month, currency | Payment and return facts | Track cash movement and successful attempts. Joining attempts to returns can multiply both. |
| mart_customer_performance | Customer natural ID, with an unknown bucket | Order and return facts, customer dimension | Track acquisition and lifetime activity across historical segments. Grouping by version splits a customer. |
| mart_product_performance | Product natural ID, with an unknown bucket | Order and return facts, product dimension | Compare lifetime product performance. Grouping by historical category splits a product. |

Marts rebuild from selected published fact history, with corrections restating
affected aggregates. Sales market relates to geography by market code. Currency
and channel use their governed codes. Customer and product marts roll up stable
natural IDs through the historical fact keys and use the reserved UNKNOWN
bucket where no version was available. Grain and amount checks run in dbt.

Gross is fulfilled quantity times unit price. Discounts apply to fulfilled
lines. Net sales is gross less discount and posted refunds. Sales recognizes
refunds in the refund month and attributes them to the original sale market
and channel. AOV divides fulfilled sales after discounts and before refunds
by distinct fulfilled orders within the row's scope. Order counts and AOV
must be recomputed at the desired grain. Monthly growth compares only
consecutive months and returns null for gaps or zero prior net sales.

Cash movement is captured payments less posted refunds. Payment success rate
is captured attempts divided by all attempts. Failed payments and pending
refunds do not enter cash movement. USD amounts convert each event using its
own currency and business-date FX and round to cents before aggregation.

Customer acquisition is the first observed fulfilled order date. A repeat
customer has at least two distinct fulfilled orders. Repeat customer rate is
the share of known purchasing customers flagged as repeat. Lifetime revenue
is fulfilled sales after discounts and posted refunds. Product reporting
includes fulfilled units and refunded amounts. Return rate in the product
mart uses distinct sold lines with a posted return divided by fulfilled
lines, since the source does not report returned units.
