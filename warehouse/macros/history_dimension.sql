{% macro history_dimension(entity, attributes) %}
select
    md5(to_json([{{ entity }}_id, epoch_us(effective_at)::varchar])) as {{ entity }}_key,
    {{ entity }}_id,
    effective_at as valid_from,
    lead(effective_at) over history as valid_to,
    first_value(name) over (
        partition by {{ entity }}_id order by source_updated_at desc,
        source_version desc, effective_at desc
    ) as name,
    {{ attributes | join(', ') }}
from {{ ref('int_' ~ entity) }}
window history as (partition by {{ entity }}_id order by effective_at)
union all
select 'UNKNOWN', null, null, null, 'Unknown'
    {%- for attribute in attributes %}, null{% endfor %}
{% endmacro %}
