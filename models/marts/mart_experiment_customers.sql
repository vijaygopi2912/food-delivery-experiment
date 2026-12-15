select *
from {{ ref('fct_experiment_customers') }}
order by customer_id
