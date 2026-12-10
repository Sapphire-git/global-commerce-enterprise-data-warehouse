select
    batch_id,
    source_line,
    source_updated_at,
    (payload->>'version')::bigint as source_version,
    (payload->>'return_id')::varchar as return_id,
    (payload->>'line_id')::bigint as line_id,
    (payload->>'order_id')::varchar as order_id,
    (payload->>'order_line_id')::bigint as order_line_id,
    (payload->>'currency')::varchar as currency,
    (payload->>'event_at')::timestamptz as event_at,
    (payload->>'business_date')::date as business_date,
    (payload->>'amount')::decimal(18,2) as amount,
    (payload->>'status')::varchar as status
from {{ source('bronze', 'return_line') }}
