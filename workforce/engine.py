"""Constrained NL-to-SQL compiler with deny-by-default scope.

The model can choose a JSON plan only. It cannot provide SQL, identifiers,
expressions, credentials or a role. Values are bound parameters.
"""
from dataclasses import dataclass
import re
import duckdb
from .metrics import METRICS, DIMENSIONS
from .data import REGIONS, DEPARTMENTS, VENDORS, MONTHS

VALUES = dict(region=REGIONS, department=DEPARTMENTS, vendor=VENDORS, month=MONTHS)
ROLES = {"executive": REGIONS, "americas": ("Americas",), "emea": ("EMEA",), "apac": ("APAC",)}

class QueryRejected(ValueError):
    pass

@dataclass(frozen=True)
class Plan:
    metric: str
    group_by: str | None = None
    filters: dict | None = None

def parse_question(question):
    if not isinstance(question, str) or len(question) > 500:
        raise QueryRejected("Question must be text of at most 500 characters.")
    q = question.lower().strip()
    # Reject explicit unsupported operations instead of silently ignoring them.
    if re.search(r"\b(delete|drop|insert|update|alter|attach|copy|export|secret|password|raw|individual|worker_id|ignore|forecast|predict|compare|versus|top|bottom|last|next|quarter|ytd|average monthly)\b", q):
        raise QueryRejected("Unsupported or unsafe request. Ask for one aggregate KPI.")
    aliases = sorted(((a, k) for k, m in METRICS.items() for a in m.aliases), key=lambda x: -len(x[0]))
    matches = [(a,k) for a,k in aliases if re.search(r"(?<!\w)"+re.escape(a)+r"(?!\w)",q)]
    if not matches:
        raise QueryRejected("Unknown metric. Choose a metric from the catalog.")
    alias, metric = matches[0]
    remainder = re.sub(r"(?<!\w)"+re.escape(alias)+r"(?!\w)", " ", q, count=1)
    groups = re.findall(r"\bby\s+(month|region|department|vendor)\b", remainder)
    if len(groups) > 1:
        raise QueryRejected("Only one grouping dimension is supported.")
    group = groups[0] if groups else None
    if group:
        remainder = re.sub(r"\bby\s+"+group+r"\b"," ",remainder)
    filters = {}
    for dim, allowed in VALUES.items():
        found = [v for v in allowed if re.search(r"(?<!\w)"+re.escape(v.lower())+r"(?!\w)", remainder)]
        if len(found)>1:
            raise QueryRejected("Only one value per filter is supported.")
        if found:
            filters[dim] = found[0]
            remainder = re.sub(r"(?<!\w)"+re.escape(found[0].lower())+r"(?!\w)"," ",remainder)
    # Closed grammar: never discard an unrecognized time period, filter or second metric.
    remainder = re.sub(r"\b(what|is|are|was|were|the|show|me|calculate|give|for|in|of|during|please|total|all|overall|2025|how|much|many|and)\b"," ",remainder)
    if re.sub(r"[\s?.!,]","",remainder):
        raise QueryRejected("Unrecognized qualifier. Use a metric, optional 'by dimension', and catalog filters.")
    return Plan(metric, group, filters)

def validate_plan(plan, role):
    if role not in ROLES:
        raise QueryRejected("Unknown role.")
    if not isinstance(plan, Plan) or not isinstance(plan.metric, str) or plan.metric not in METRICS:
        raise QueryRejected("Unknown metric.")
    if plan.group_by is not None and plan.group_by not in DIMENSIONS:
        raise QueryRejected("Unknown grouping dimension.")
    filters = plan.filters if plan.filters is not None else {}
    if not isinstance(filters, dict):
        raise QueryRejected("Invalid filters.")
    for key, value in filters.items():
        if key not in VALUES or not isinstance(value, str) or value not in VALUES[key]:
            raise QueryRejected("Invalid filter.")
    if "region" in filters and filters["region"] not in ROLES[role]:
        raise QueryRejected("Region outside authorized scope.")
    return filters

def compile_query(plan, role):
    filters = validate_plan(plan, role)
    scope = ROLES[role]
    conditions = ["region IN (" + ",".join("?" for _ in scope) + ")"]
    params = list(scope)
    for key in sorted(filters):
        conditions.append(key + " = ?")
        params.append(filters[key])
    group = plan.group_by
    projection = (group + ", " if group else "") + METRICS[plan.metric].expression + " AS value"
    sql = "SELECT " + projection + " FROM workforce WHERE " + " AND ".join(conditions)
    if group:
        sql += " GROUP BY " + group + " ORDER BY " + group
    return sql, params

def execute_plan(db, plan, role):
    sql, params = compile_query(plan, role)
    with duckdb.connect(str(db), read_only=True, config={"enable_external_access": "false"}) as con:
        result = con.execute(sql, params)
        return {"metric": plan.metric, "definition": METRICS[plan.metric].definition,
                "unit": METRICS[plan.metric].unit, "sql": sql, "parameters": params,
                "columns": [d[0] for d in result.description], "rows": result.fetchall()}

def ask(db, question, role="americas"):
    return execute_plan(db, parse_question(question), role)
