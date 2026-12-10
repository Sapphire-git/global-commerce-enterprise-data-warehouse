{% macro latest_source_version(model, keys) %}
select *
from {{ ref(model) }}
qualify row_number() over (
    partition by {{ keys | join(', ') }}
    order by source_version desc, source_updated_at desc,
             batch_id desc, source_line desc
) = 1
{% endmacro %}
