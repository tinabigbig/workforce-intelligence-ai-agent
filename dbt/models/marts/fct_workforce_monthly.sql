select month, region, department, vendor,
       count(*) as worker_months,
       count(distinct worker_id) as active_workers,
       sum(hours) as hours,
       sum(actual_spend) as actual_spend,
       sum(budget) as budget,
       sum(completed) as output_units
from {{ ref('stg_workforce') }}
group by month, region, department, vendor
