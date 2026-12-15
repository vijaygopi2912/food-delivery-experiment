select
    customer_id,
    upper(left(trim(zone), 1)) || lower(substr(trim(zone), 2)) as zone  -- ' outer ' and 'OUTER' become 'Outer'
from {{ source('raw', 'customers') }}
