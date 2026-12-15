-- One row per order in the six-month history. Experiment orders are kept apart on purpose.
select
    *,
    case when is_delivered then
        row_number() over (partition by customer_id, is_delivered order by ordered_at)
    end as delivered_order_number
from {{ ref('stg_orders') }}
