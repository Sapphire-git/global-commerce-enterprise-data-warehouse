select
    batch_id,
    source_line,
    source_updated_at,
    (payload->>'version')::bigint as source_version,
    (payload->>'business_date')::date as business_date,
    (payload->>'currency')::varchar as currency,
    (payload->>'usd_rate')::decimal(18,6) as usd_rate
from {{ source('bronze', 'fx_rate') }}
