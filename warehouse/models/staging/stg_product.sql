select
    batch_id,
    source_line,
    source_updated_at,
    (payload->>'version')::bigint as source_version,
    (payload->>'product_id')::varchar as product_id,
    (payload->>'effective_at')::timestamptz as effective_at,
    (payload->>'name')::varchar as name,
    (payload->>'category')::varchar as category
from {{ source('bronze', 'product') }}
