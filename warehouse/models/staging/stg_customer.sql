select
    batch_id,
    source_line,
    source_updated_at,
    (payload->>'version')::bigint as source_version,
    (payload->>'customer_id')::varchar as customer_id,
    (payload->>'effective_at')::timestamptz as effective_at,
    (payload->>'name')::varchar as name,
    (payload->>'market')::varchar as market,
    (payload->>'segment')::varchar as segment
from {{ source('bronze', 'customer') }}
