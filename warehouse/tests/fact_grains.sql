select 'order_line' as entity, order_id as business_id, line_id, count(*) as row_count
from {{ ref('fact_order_line') }}
group by order_id, line_id having count(*) > 1
union all
select 'payment', payment_id, null, count(*)
from {{ ref('fact_payment') }}
group by payment_id having count(*) > 1
union all
select 'return_line', return_id, line_id, count(*)
from {{ ref('fact_return_line') }}
group by return_id, line_id having count(*) > 1
