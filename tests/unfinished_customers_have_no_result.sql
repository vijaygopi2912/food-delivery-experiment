-- Fails if a customer gets a repeat-order result before we have watched them for long enough.
select customer_id
from {{ ref('dim_customers') }}
where (days_observed < 30 and repeated_within_30_days is not null)
   or (days_observed < 74 and became_regular is not null)
