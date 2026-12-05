"""Versioned semantic contract. Expressions are code-owned, never user supplied."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Metric:
    expression: str
    definition: str
    aliases: tuple[str, ...]
    unit: str

METRICS = {
    "vendor_spend": Metric("SUM(hours * rate)", "Actual labour spend in the selected period; excludes non-labour fees.", ("vendor spend","labour cost","labor cost","actual spend","workforce cost","spend"), "CAD"),
    "budget": Metric("SUM(budget)", "Planned labour budget for the selected worker-months.", ("budget","planned cost"), "CAD"),
    "budget_variance": Metric("SUM(hours * rate - budget)", "Actual labour spend minus budget; positive means overspend.", ("budget variance","overspend","variance"), "CAD"),
    "budget_variance_pct": Metric("100.0 * SUM(hours * rate - budget) / NULLIF(SUM(budget), 0)", "Actual minus budget divided by budget, as a percentage.", ("budget variance percent","variance percentage"), "%"),
    "headcount": Metric("COUNT(DISTINCT worker_id)", "Distinct workers active at any time within the selected period; not end-of-period headcount.", ("headcount","workers","people"), "workers"),
    "worker_months": Metric("COUNT(*)", "Number of active worker-month records.", ("worker months","worker-months"), "worker-months"),
    "hours": Metric("SUM(hours)", "Total recorded labour hours.", ("total hours","hours"), "hours"),
    "fte_months": Metric("SUM(hours) / 160.0", "Total hours divided by 160; additive FTE-months, not average FTE.", ("fte months","fte-months"), "FTE-months"),
    "average_rate": Metric("SUM(hours * rate) / NULLIF(SUM(hours), 0)", "Hours-weighted hourly labour rate.", ("average rate","hourly rate"), "CAD/hour"),
    "cost_per_worker": Metric("SUM(hours * rate) / NULLIF(COUNT(DISTINCT worker_id), 0)", "Period spend per distinct active worker.", ("cost per worker","spend per worker"), "CAD/worker"),
    "output": Metric("SUM(completed)", "Total completed synthetic work units.", ("work units","output","completed tasks"), "units"),
    "productivity": Metric("SUM(completed) / NULLIF(SUM(hours), 0)", "Completed units per labour hour.", ("productivity","units per hour"), "units/hour"),
    "cost_per_unit": Metric("SUM(hours * rate) / NULLIF(SUM(completed), 0)", "Labour spend per completed unit.", ("cost per unit",), "CAD/unit"),
    "vendor_count": Metric("COUNT(DISTINCT vendor)", "Distinct vendors with active assignments.", ("vendor count","number of vendors"), "vendors"),
    "department_count": Metric("COUNT(DISTINCT department)", "Distinct departments with active assignments.", ("department count","number of departments"), "departments"),
}
DIMENSIONS = ("month", "region", "department", "vendor")
