select
    batch_id,
    source_line,
    source_updated_at,
    (payload->>'version')::bigint as source_version,
    (payload->>'market')::varchar as market,
    (payload->>'country')::varchar as country,
    (payload->>'timezone')::varchar as timezone
from {{ source('bronze', 'geography') }}
