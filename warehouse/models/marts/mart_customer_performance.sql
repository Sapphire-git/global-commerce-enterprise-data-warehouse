with activity as (
    select customer_key, order_id, business_date, gross_sales_usd - discount_usd as net_usd
    from {{ ref('fact_order_line') }}
    where status = 'fulfilled'
    union all
    select customer_key, null, null, -amount_usd
    from {{ ref('fact_return_line') }}
    where status = 'posted'
)
select coalesce(dim.customer_id, 'UNKNOWN') as customer_id,
       min(activity.business_date) as acquired_on,
       count(distinct activity.order_id) as fulfilled_orders,
       count(distinct activity.order_id) >= 2 as is_repeat_customer,
       sum(activity.net_usd) as lifetime_revenue_usd
from activity left join {{ ref('dim_customer') }} dim using (customer_key)
group by coalesce(dim.customer_id, 'UNKNOWN')
