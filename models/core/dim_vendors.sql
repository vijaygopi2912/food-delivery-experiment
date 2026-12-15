select vendor_id, vendor_name, cuisine, zone
from {{ ref('stg_vendors') }}
