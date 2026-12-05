"""Generate reproducible benchmark and scenario results, not hand-written scores."""
import json
from pathlib import Path
import tempfile
from workforce.data import build_database
from workforce.planning import monthly_history, backtest, cost_scenario

def main():
    with tempfile.TemporaryDirectory() as tmp:
        db=build_database(Path(tmp)/"demo.duckdb")
        hist=monthly_history(db,"executive")
        base=sum(x["spend"] for x in hist)
        report={"dataset":"synthetic 2025, seed 42","months":len(hist),
                "evaluation":"expanding-window one-step forecast; train months 1-6, test months 7-12",
                "headcount":backtest([x["headcount"] for x in hist]),
                "spend":backtest([x["spend"] for x in hist]),
                "scenario_5pct_hours_3pct_rate":cost_scenario(base,.05,.03,10000)}
        print(json.dumps(report,indent=2))
        Path("evaluation_results.json").write_text(json.dumps(report,indent=2)+"\n")
if __name__=="__main__":
    main()
