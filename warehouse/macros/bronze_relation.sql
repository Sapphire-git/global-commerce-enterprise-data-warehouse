{% macro bronze_relation(entity) %}
    {% set relation = source('bronze', entity) %}
    {% set files = var('bronze_files', none) %}
    {% if files is none %}
        {{ relation }}
    {% else %}
        read_parquet([
        {%- for path in files[entity] %}
            '{{ path | replace("'", "''") }}'{% if not loop.last %},{% endif %}
        {%- endfor %}
        ])
    {% endif %}
{% endmacro %}
