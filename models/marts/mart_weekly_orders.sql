select
    date_trunc('week', o.order_date)::date as week_start,
    v.cuisine,
    count(*) as delivered_orders,
    count(*) filter (where o.is_late) as late_orders,
    sum(o.basket_aed) as basket_aed
from {{ ref('fct_orders') }} as o
inner join {{ ref('dim_vendors') }} as v on o.vendor_id = v.vendor_id
where o.is_delivered
group by all
order by week_start, cuisine
