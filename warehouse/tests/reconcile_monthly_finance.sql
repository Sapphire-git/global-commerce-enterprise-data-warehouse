with expected_events as (
    select date_trunc('month', p.business_date)::date as month_start, p.currency,
           1 as attempts, (p.status = 'captured')::integer as captures,
           case when p.status = 'captured' then p.amount else 0 end as captured_local,
           case when p.status = 'captured' then round(p.amount * fx.usd_rate, 2) else 0 end as captured_usd,
           0 as refund_local, 0 as refund_usd
    from {{ ref('int_payment') }} p
    join {{ ref('int_fx_rate') }} fx using (business_date, currency)
    union all
    select date_trunc('month', r.business_date)::date, r.currency, 0, 0, 0, 0,
           r.amount, round(r.amount * fx.usd_rate, 2)
    from {{ ref('int_return_line') }} r
    join {{ ref('int_fx_rate') }} fx using (business_date, currency)
    where r.status = 'posted'
),
expected as (
    select month_start, currency, sum(attempts) as payment_attempts, sum(captures) as captured_attempts,
           sum(captured_local) as captured_local, sum(captured_usd) as captured_usd,
           sum(refund_local) as refunds_local, sum(refund_usd) as refunds_usd,
           sum(captured_local - refund_local) as cash_net_local,
           sum(captured_usd - refund_usd) as cash_net_usd
    from expected_events
    group by month_start, currency
),
actual as (
    select month_start, currency, payment_attempts, captured_attempts, captured_local, captured_usd,
           refunds_local, refunds_usd, cash_net_local, cash_net_usd from {{ ref('mart_financial_performance') }}
)
select * from expected
except all
select * from actual
union all
(
    select * from actual
    except all
    select * from expected
)
