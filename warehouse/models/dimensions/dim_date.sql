with event_dates as (
    select business_date from {{ ref('int_order_line') }}
    union all select business_date from {{ ref('int_payment') }}
    union all select business_date from {{ ref('int_return_line') }}
),
bounds as (
    select min(business_date) as first_date, max(business_date) as last_date
    from event_dates
)
select day::date as business_date, year(day) as year, month(day) as month,
       date_trunc('month', day)::date as month_start
from bounds, lateral generate_series(first_date, last_date, interval 1 day) as calendar(day)
