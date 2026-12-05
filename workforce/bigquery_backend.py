"""Optional BigQuery execution using the same allowlisted plan compiler.

The dataset must contain only synthetic demo data. Configure IAM independently.
"""
import re
from .engine import compile_query

def query_bigquery(plan, role, project, dataset):
    from google.cloud import bigquery
    if not re.fullmatch(r"[a-z][a-z0-9-]{4,29}", project) or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", dataset):
        raise ValueError("Invalid project or dataset.")
    sql, params = compile_query(plan, role)
    sql = sql.replace("FROM workforce WHERE", f"FROM `{project}.{dataset}.workforce` WHERE")
    for i in range(len(params)):
        sql = sql.replace("?", f"@p{i}", 1)
    cfg = bigquery.QueryJobConfig(
        query_parameters=[bigquery.ScalarQueryParameter(f"p{i}", "STRING", v) for i,v in enumerate(params)],
        maximum_bytes_billed=100_000_000,
        use_legacy_sql=False,
    )
    result = bigquery.Client(project=project).query(sql, job_config=cfg).result(timeout=30)
    return {"columns":[f.name for f in result.schema],"rows":[tuple(r.values()) for r in result],"sql":sql}
