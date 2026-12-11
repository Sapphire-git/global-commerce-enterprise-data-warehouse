with expected_orders as (
    select coalesce(sum(round(o.quantity * o.unit_price * fx.usd_rate, 2)), 0) as gross,
           coalesce(sum(round(o.discount * fx.usd_rate, 2)), 0) as discounts
    from {{ ref('int_order_line') }} o
    join {{ ref('int_fx_rate') }} fx using (business_date, currency)
    where o.status = 'fulfilled'
),
expected_refunds as (
    select coalesce(sum(round(r.amount * fx.usd_rate, 2)), 0) as refunds
    from {{ ref('int_return_line') }} r
    join {{ ref('int_fx_rate') }} fx using (business_date, currency)
    where r.status = 'posted'
),
actual_sales as (
    select coalesce(sum(gross_sales_usd), 0) as gross,
           coalesce(sum(discounts_usd), 0) as discounts,
           coalesce(sum(refunds_usd), 0) as refunds,
           coalesce(sum(net_sales_usd), 0) as net
    from {{ ref('mart_sales_performance') }}
)
select expected_orders.*, expected_refunds.*, actual_sales.net
from expected_orders, expected_refunds, actual_sales
where expected_orders.gross <> actual_sales.gross
   or expected_orders.discounts <> actual_sales.discounts
   or expected_refunds.refunds <> actual_sales.refunds
   or expected_orders.gross - expected_orders.discounts - expected_refunds.refunds <> actual_sales.net
   or actual_sales.net <> coalesce((select sum(lifetime_revenue_usd) from {{ ref('mart_customer_performance') }}), 0)
   or actual_sales.net <> coalesce((select sum(net_sales_usd) from {{ ref('mart_product_performance') }}), 0)
