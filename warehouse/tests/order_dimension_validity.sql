select orders.order_id, orders.line_id
from {{ ref('fact_order_line') }} as orders
left join {{ ref('dim_customer') }} as customer using (customer_key)
left join {{ ref('dim_product') }} as product using (product_key)
where customer.customer_key is null
   or product.product_key is null
   or (customer.customer_key <> 'UNKNOWN' and (
       orders.customer_id <> customer.customer_id or orders.event_at < customer.valid_from
       or orders.event_at >= customer.valid_to))
   or (product.product_key <> 'UNKNOWN' and (
       orders.product_id <> product.product_id or orders.event_at < product.valid_from
       or orders.event_at >= product.valid_to))
