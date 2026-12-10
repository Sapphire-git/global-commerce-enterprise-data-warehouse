select
    batch_id,
    source_line,
    source_updated_at,
    (payload->>'version')::bigint as source_version,
    (payload->>'channel')::varchar as channel,
    (payload->>'name')::varchar as name
from {{ source('bronze', 'sales_channel') }}
