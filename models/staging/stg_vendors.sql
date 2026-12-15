select vendor_id, vendor_name, cuisine, zone
from {{ source('raw', 'vendors') }}
