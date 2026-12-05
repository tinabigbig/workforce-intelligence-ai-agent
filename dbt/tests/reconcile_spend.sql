with raw as (select sum(actual_spend) as amount from {{ ref('stg_workforce') }}),
mart as (select sum(actual_spend) as amount from {{ ref('fct_workforce_monthly') }})
select raw.amount as source_total, mart.amount as mart_total
from raw cross join mart
where abs(raw.amount - mart.amount) > 0.01
