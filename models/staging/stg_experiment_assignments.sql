select customer_id, experiment_group, cast(assigned_on as date) as assigned_on
from {{ source('raw', 'experiment_assignments') }}
