"""Scoped monthly forecasting and transparent, non-causal cost scenarios."""
import math
import duckdb
from .engine import ROLES, QueryRejected

def monthly_history(db, role):
    if role not in ROLES:
        raise QueryRejected("Unknown role.")
    scope = ROLES[role]
    sql = ("SELECT month, COUNT(DISTINCT worker_id), SUM(hours*rate) "
           "FROM workforce WHERE region IN (" + ",".join("?" for _ in scope) +
           ") GROUP BY month ORDER BY month")
    with duckdb.connect(str(db), read_only=True, config={"enable_external_access":"false"}) as con:
        return [{"month":m,"headcount":n,"spend":s} for m,n,s in con.execute(sql,list(scope)).fetchall()]

def predict(history, method):
    if not history or any(not math.isfinite(x) or x<0 for x in history):
        raise ValueError("History must contain finite nonnegative values.")
    if method=="naive":
        return history[-1]
    if method=="mean3":
        return sum(history[-3:])/len(history[-3:])
    if method=="trend":
        n=len(history)
        if n<2:
            return history[-1]
        xbar=(n-1)/2
        ybar=sum(history)/n
        slope=sum((i-xbar)*(y-ybar) for i,y in enumerate(history))/sum((i-xbar)**2 for i in range(n))
        return max(0,ybar+slope*(n-xbar))
    raise ValueError("Unknown method.")

def backtest(values, min_train=6):
    if min_train<3 or len(values)<=min_train:
        raise ValueError("Insufficient history.")
    methods={}
    for method in ("naive","mean3","trend"):
        forecasts=[predict(values[:i],method) for i in range(min_train,len(values))]
        actual=values[min_train:]
        errors=[p-y for p,y in zip(forecasts,actual)]
        methods[method]={"mae":sum(abs(e) for e in errors)/len(errors),
                         "rmse":math.sqrt(sum(e*e for e in errors)/len(errors)),
                         "wape":sum(abs(e) for e in errors)/sum(abs(y) for y in actual) if sum(abs(y) for y in actual)>0 else None,
                         "predictions":forecasts,"actual":actual,"next_forecast":predict(values,method)}
    return methods

def cost_scenario(base_spend, hours_reduction, rate_reduction, transition_cost=0):
    vals=(base_spend,hours_reduction,rate_reduction,transition_cost)
    if any(not isinstance(v,(float,int)) or not math.isfinite(v) for v in vals):
        raise ValueError("Scenario inputs must be finite numbers.")
    if base_spend<0 or transition_cost<0 or not 0<=hours_reduction<=.3 or not 0<=rate_reduction<=.3:
        raise ValueError("Invalid scenario. Reduction assumptions must be between 0 and 30%.")
    proposed=base_spend*(1-hours_reduction)*(1-rate_reduction)+transition_cost
    return {"baseline":base_spend,"scenario_cost":proposed,"net_savings":base_spend-proposed,
            "savings_pct":100*(base_spend-proposed)/base_spend if base_spend else None,
            "assumption":"Constant mix and productivity; no causal or contractual guarantee."}
