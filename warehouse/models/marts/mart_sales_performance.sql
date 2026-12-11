with sales as (
    select date_trunc('month', business_date)::date as month_start,
           market, channel, currency,
           count(distinct order_id) as orders,
           sum(gross_sales_local) as gross_sales_local,
           sum(discount_local) as discounts_local,
           sum(gross_sales_usd) as gross_sales_usd,
           sum(discount_usd) as discounts_usd
    from {{ ref('fact_order_line') }}
    where status = 'fulfilled'
    group by all
),
refunds as (
    select date_trunc('month', business_date)::date as month_start,
           market, channel, currency, sum(amount) as refunds_local, sum(amount_usd) as refunds_usd
    from {{ ref('fact_return_line') }}
    where status = 'posted'
    group by all
),
monthly as (
    select month_start, market, channel, currency,
           coalesce(orders, 0) as orders,
           coalesce(gross_sales_local, 0) as gross_sales_local,
           coalesce(discounts_local, 0) as discounts_local,
           coalesce(refunds_local, 0) as refunds_local,
           coalesce(gross_sales_usd, 0) as gross_sales_usd,
           coalesce(discounts_usd, 0) as discounts_usd,
           coalesce(refunds_usd, 0) as refunds_usd
    from sales full outer join refunds using (month_start, market, channel, currency)
),
with_prior as (
    select *, gross_sales_local - discounts_local - refunds_local as net_sales_local,
              gross_sales_usd - discounts_usd - refunds_usd as net_sales_usd,
              round((gross_sales_usd - discounts_usd) / nullif(orders, 0), 2)::decimal(24,2) as aov_usd,
              lag(month_start) over series as prior_month,
              lag(net_sales_usd) over series as prior_net
    from monthly
    window series as (partition by market, channel, currency order by month_start)
)
select with_prior.* exclude (prior_month, prior_net), geography.country,
       case when prior_month + interval 1 month = month_start
            then (net_sales_usd - prior_net) / nullif(prior_net, 0) end as monthly_growth_rate
from with_prior left join {{ ref('dim_geography') }} as geography using (market)
