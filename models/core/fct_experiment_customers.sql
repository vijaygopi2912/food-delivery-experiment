-- One row per customer in the SIMULATED free delivery experiment, including those who ordered nothing.
with orders as (
    select
        customer_id,
        count(*) as orders,
        sum(basket_aed) as basket_aed,
        sum(delivery_fee_aed) as delivery_fees_aed,
        count(*) filter (where is_late) as late_orders
    from {{ ref('stg_experiment_orders') }}
    where is_delivered
    group by customer_id
)

select
    a.customer_id,
    a.experiment_group,
    c.zone,
    case when a.assigned_on - c.first_order_date <= 30 then 'New (30 days or less)' else 'Older' end as customer_age,
    coalesce(o.orders, 0) as orders,
    coalesce(o.basket_aed, 0) as basket_aed,
    coalesce(o.delivery_fees_aed, 0) as delivery_fees_aed,
    coalesce(o.late_orders, 0) as late_orders,
    -- Profit = our share of the basket + the fee the customer paid - the cost of delivering.
    round(
        coalesce(o.basket_aed, 0) * {{ assumption('margin_rate') }}
        + coalesce(o.delivery_fees_aed, 0)
        - coalesce(o.orders, 0) * {{ assumption('courier_cost') }},
        2
    ) as profit_aed
from {{ ref('stg_experiment_assignments') }} as a
inner join {{ ref('dim_customers') }} as c on a.customer_id = c.customer_id
left join orders as o on a.customer_id = o.customer_id
