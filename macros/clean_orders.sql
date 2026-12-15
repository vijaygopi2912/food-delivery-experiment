{# The order history and the experiment orders share one file layout and one cleaning step. #}
{% macro clean_orders(relation) %}
select distinct  -- the export repeats some rows exactly
    order_id,
    customer_id,
    vendor_id,
    cast(ordered_at as timestamp) as ordered_at,
    cast(ordered_at as date) as order_date,
    cast(basket_aed as decimal(10, 2)) as basket_aed,
    cast(delivery_fee_aed as decimal(10, 2)) as delivery_fee_aed,
    voucher_used,
    status = 'delivered' as is_delivered,
    coalesce(actual_minutes - promised_minutes > {{ var('late_after_minutes') }}, false) as is_late
from {{ relation }}
{% endmacro %}
