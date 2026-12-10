select
    batch_id,
    source_line,
    source_updated_at,
    (payload->>'version')::bigint as source_version,
    (payload->>'currency')::varchar as currency,
    (payload->>'name')::varchar as name
from {{ source('bronze', 'currency') }}
