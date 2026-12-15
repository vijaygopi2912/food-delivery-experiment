select
    c.customer_id,
    c.zone,
    c.first_order_date,
    date_trunc('month', c.first_order_date)::date as first_order_month,
    v.cuisine as first_cuisine,
    case when c.first_order_late then 'Late' else 'On time' end as first_delivery,
    case when c.first_order_voucher then 'Voucher' else 'No voucher' end as first_order_offer,
    case least(c.orders_days_0_to_14, 3) when 1 then '1 order' when 2 then '2 orders' else '3+ orders' end
        as first_two_weeks,
    c.days_observed,
    c.days_to_second_order,
    c.repeated_within_30_days::int as repeated_within_30_days,
    c.became_regular::int as became_regular
from {{ ref('dim_customers') }} as c
inner join {{ ref('dim_vendors') }} as v on c.first_vendor_id = v.vendor_id
order by c.customer_id
