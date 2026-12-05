select month,
       count(distinct worker_id) as active_workers,
       sum(hours) as hours,
       sum(actual_spend) as actual_spend,
       sum(budget) as budget,
       sum(actual_spend) - sum(budget) as budget_variance,
       sum(hours) / 160.0 as fte_months
from {{ ref('stg_workforce') }}
group by month
