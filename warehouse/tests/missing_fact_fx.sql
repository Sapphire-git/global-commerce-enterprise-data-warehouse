select 'order_line' as entity, order_id as business_id
from {{ ref('fact_order_line') }} where usd_rate is null
union all
select 'payment', payment_id
from {{ ref('fact_payment') }} where usd_rate is null
union all
select 'return_line', return_id
from {{ ref('fact_return_line') }} where usd_rate is null
