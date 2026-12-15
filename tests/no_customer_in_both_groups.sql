-- Fails if any customer was assigned to both groups, or was charged as if they were in the other one.
select customer_id
from {{ ref('stg_experiment_assignments') }}
group by customer_id
having count(distinct experiment_group) > 1

union

select o.customer_id
from {{ ref('stg_experiment_orders') }} as o
inner join {{ ref('stg_experiment_assignments') }} as a on o.customer_id = a.customer_id
where (a.experiment_group = 'Free delivery') <> (o.delivery_fee_aed = 0)
