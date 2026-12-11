{% if var('incremental_order_staging', false) %}
    {{ config(materialized='incremental', incremental_strategy='append') }}
{% endif %}
select
    batch_id,
    source_line,
    source_updated_at,
    (payload->>'version')::bigint as source_version,
    (payload->>'order_id')::varchar as order_id,
    (payload->>'line_id')::bigint as line_id,
    (payload->>'customer_id')::varchar as customer_id,
    (payload->>'product_id')::varchar as product_id,
    (payload->>'market')::varchar as market,
    (payload->>'channel')::varchar as channel,
    (payload->>'currency')::varchar as currency,
    (payload->>'event_at')::timestamptz as event_at,
    (payload->>'business_date')::date as business_date,
    (payload->>'quantity')::bigint as quantity,
    (payload->>'unit_price')::decimal(18,2) as unit_price,
    (payload->>'discount')::decimal(18,2) as discount,
    (payload->>'status')::varchar as status
from {{ bronze_relation('order_line') }} as bronze
{% if is_incremental() %}
where not exists (
    select 1 from {{ this }} as loaded
    where bronze.batch_id = loaded.batch_id
      and bronze.source_line = loaded.source_line
)
{% endif %}
