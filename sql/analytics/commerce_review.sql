-- Report in USD when combining markets with different currencies.
select month_start, country, channel, sum(net_sales_usd) as net_sales_usd
from mart_sales_performance
group by month_start, country, channel
order by month_start, country, channel;

-- The numerator and denominator are additive across cash mart rows.
select sum(captured_attempts) / nullif(sum(payment_attempts), 0) as payment_success_rate,
       sum(cash_net_usd) as cash_net_usd
from mart_financial_performance;

-- Customer cohort sizes include only known purchasing customers.
select date_trunc('month', acquired_on)::date as acquisition_month,
       count(*) as acquired_customers,
       avg(is_repeat_customer::integer) as repeat_customer_rate
from mart_customer_performance
where acquired_on is not null and customer_id <> 'UNKNOWN'
group by acquisition_month
order by acquisition_month;
