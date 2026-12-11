select 'order' as entity, f.order_id as business_id
from {{ ref('fact_order_line') }} f
left join {{ ref('dim_geography') }} g using (market)
left join {{ ref('dim_sales_channel') }} c using (channel)
left join {{ ref('dim_currency') }} x using (currency)
left join {{ ref('dim_date') }} d using (business_date)
where g.market is null or c.channel is null or x.currency is null or d.business_date is null
union all
select 'payment', p.payment_id
from {{ ref('fact_payment') }} p
left join {{ ref('dim_currency') }} x using (currency)
left join {{ ref('dim_date') }} d using (business_date)
where x.currency is null or d.business_date is null
   or not exists (select 1 from {{ ref('fact_order_line') }} f where f.order_id = p.order_id)
union all
select 'return', r.return_id
from {{ ref('fact_return_line') }} r
left join {{ ref('fact_order_line') }} f
  on r.order_id = f.order_id and r.order_line_id = f.line_id
left join {{ ref('dim_currency') }} x on r.currency = x.currency
left join {{ ref('dim_date') }} d on r.business_date = d.business_date
where f.order_id is null or x.currency is null or d.business_date is null
   or (r.status = 'posted' and f.status <> 'fulfilled')
