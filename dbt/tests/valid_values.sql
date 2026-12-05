select * from {{ ref('stg_workforce') }}
where hours is null or hours <= 0 or rate is null or rate <= 0
   or budget is null or budget < 0 or completed is null or completed < 0
   or region is null or region not in ('Americas','EMEA','APAC')
   or contract_end is null or contract_end < month
