select
    returns.*,
    coalesce(orders.customer_key, 'UNKNOWN') as customer_key,
    coalesce(orders.product_key, 'UNKNOWN') as product_key,
    orders.market,
    orders.channel,
    fx.usd_rate,
    round(returns.amount * fx.usd_rate, 2)::decimal(24,2) as amount_usd
from {{ ref('int_return_line') }} as returns
left join {{ ref('fact_order_line') }} as orders
    on returns.order_id = orders.order_id and returns.order_line_id = orders.line_id
left join {{ ref('int_fx_rate') }} as fx
    on returns.business_date = fx.business_date and returns.currency = fx.currency
