{# Reads one number from data/assumptions.csv, so costs and margins live in one place. #}
{% macro assumption(name) -%}
(select value from {{ ref('stg_assumptions') }} where name = '{{ name }}')
{%- endmacro %}
