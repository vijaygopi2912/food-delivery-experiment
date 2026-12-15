select name, cast(value as double) as value, unit, used_for, meaning
from {{ source('raw', 'assumptions') }}
