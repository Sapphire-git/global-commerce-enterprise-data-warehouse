with movements as (
    select date_trunc('month', business_date)::date as month_start, currency,
           1 as attempts, (status = 'captured')::integer as captures,
           case when status = 'captured' then amount else 0 end as captured_local,
           case when status = 'captured' then amount_usd else 0 end as captured_usd,
           0 as refunds_local, 0 as refunds_usd
    from {{ ref('fact_payment') }}
    union all
    select date_trunc('month', business_date)::date, currency, 0, 0, 0, 0, amount, amount_usd
    from {{ ref('fact_return_line') }}
    where status = 'posted'
)
select month_start, currency, sum(attempts) as payment_attempts, sum(captures) as captured_attempts,
       sum(captures) / nullif(sum(attempts), 0) as payment_success_rate,
       sum(captured_local) as captured_local, sum(refunds_local) as refunds_local,
       sum(captured_local - refunds_local) as cash_net_local,
       sum(captured_usd) as captured_usd, sum(refunds_usd) as refunds_usd,
       sum(captured_usd - refunds_usd) as cash_net_usd
from movements
group by month_start, currency
