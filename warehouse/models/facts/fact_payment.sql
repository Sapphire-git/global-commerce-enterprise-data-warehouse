select
    payment.*,
    fx.usd_rate,
    round(payment.amount * fx.usd_rate, 2)::decimal(24,2) as amount_usd
from {{ ref('int_payment') }} as payment
left join {{ ref('int_fx_rate') }} as fx
    on payment.business_date = fx.business_date and payment.currency = fx.currency
