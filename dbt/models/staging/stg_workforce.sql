select worker_id, month, region, department, vendor,
       hours, rate, budget, completed, contract_end,
       hours * rate as actual_spend
from {{ source('raw', 'workforce') }}
