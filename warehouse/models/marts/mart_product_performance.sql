with posted_returns as (
    select order_id, order_line_id, sum(amount_usd) as refunds_usd
    from {{ ref('fact_return_line') }}
    where status = 'posted'
    group by order_id, order_line_id
)
select coalesce(product.product_id, 'UNKNOWN') as product_id,
       count(*) as sold_lines, sum(orders.quantity) as units_sold,
       count(refunds.order_id) as returned_lines,
       count(refunds.order_id) / count(*) as line_return_rate,
       sum(coalesce(refunds.refunds_usd, 0)) as refunds_usd,
       sum(orders.gross_sales_usd - orders.discount_usd - coalesce(refunds.refunds_usd, 0)) as net_sales_usd
from {{ ref('fact_order_line') }} orders
left join posted_returns refunds
  on orders.order_id = refunds.order_id and orders.line_id = refunds.order_line_id
left join {{ ref('dim_product') }} product using (product_key)
where orders.status = 'fulfilled'
group by coalesce(product.product_id, 'UNKNOWN')
