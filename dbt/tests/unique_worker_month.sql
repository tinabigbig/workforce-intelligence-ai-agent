select worker_id, month
from {{ ref('stg_workforce') }}
group by worker_id, month
having count(*) <> 1
