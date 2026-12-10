select
    orders.*,
    coalesce(customer.customer_key, 'UNKNOWN') as customer_key,
    coalesce(product.product_key, 'UNKNOWN') as product_key,
    fx.usd_rate,
    case when orders.status = 'fulfilled' then orders.quantity * orders.unit_price
         else 0 end::decimal(24,2) as gross_sales_local,
    case when orders.status = 'fulfilled' then orders.discount
         else 0 end::decimal(24,2) as discount_local,
    round(gross_sales_local * fx.usd_rate, 2)::decimal(24,2) as gross_sales_usd,
    round(discount_local * fx.usd_rate, 2)::decimal(24,2) as discount_usd
from {{ ref('int_order_line') }} as orders
left join {{ ref('dim_customer') }} as customer
    on orders.customer_id = customer.customer_id
   and orders.event_at >= customer.valid_from
   and (orders.event_at < customer.valid_to or customer.valid_to is null)
left join {{ ref('dim_product') }} as product
    on orders.product_id = product.product_id
   and orders.event_at >= product.valid_from
   and (orders.event_at < product.valid_to or product.valid_to is null)
left join {{ ref('int_fx_rate') }} as fx
    on orders.business_date = fx.business_date and orders.currency = fx.currency
