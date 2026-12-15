-- One row per customer. The repeat-order metrics are defined here and nowhere else.
with first_orders as (
    select * from {{ ref('fct_orders') }} where delivered_order_number = 1
),

activity as (
    select
        f.customer_id,
        min(o.order_date - f.order_date) filter (where o.delivered_order_number = 2) as days_to_second_order,
        count(*) filter (where o.order_date - f.order_date <= 14) as orders_days_0_to_14,
        count(*) filter (where o.order_date - f.order_date between 15 and 74) as orders_days_15_to_74
    from first_orders as f
    inner join {{ ref('fct_orders') }} as o on f.customer_id = o.customer_id and o.is_delivered
    group by f.customer_id
),

joined as (
    select
        c.customer_id,
        c.zone,
        f.order_date as first_order_date,
        date '{{ var("last_history_date") }}' - f.order_date as days_observed,
        f.vendor_id as first_vendor_id,
        f.is_late as first_order_late,
        f.voucher_used as first_order_voucher,
        isodow(f.order_date) >= 6 as first_order_weekend,
        f.basket_aed as first_basket_aed,
        a.days_to_second_order,
        a.orders_days_0_to_14,
        a.orders_days_15_to_74
    from {{ ref('stg_customers') }} as c
    inner join first_orders as f on c.customer_id = f.customer_id
    inner join activity as a on c.customer_id = a.customer_id
)

select
    *,
    -- Empty when we have not watched the customer for long enough to know.
    case when days_observed >= 30 then coalesce(days_to_second_order <= 30, false) end as repeated_within_30_days,
    case when days_observed >= 74 then orders_days_15_to_74 >= 3 end as became_regular
from joined
