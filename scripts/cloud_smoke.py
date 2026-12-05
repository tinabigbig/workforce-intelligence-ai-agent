"""Opt-in live integration checks; requires authorized credentials and preloaded synthetic table."""
import os
import tempfile
from pathlib import Path
from workforce.data import build_database
from workforce.engine import Plan, execute_plan, QueryRejected
from workforce.gemini import gemini_plan
from workforce.bigquery_backend import query_bigquery

def main():
    project=os.environ["BQ_PROJECT"]
    dataset=os.environ["BQ_DATASET"]
    with tempfile.TemporaryDirectory() as tmp:
        db=build_database(Path(tmp)/"demo.duckdb")
        for question, expected in [
            ("Show vendor spend by department",Plan("vendor_spend","department",{})),
            ("How many workers were active in 2025-06?",Plan("headcount",None,{"month":"2025-06"})),
            ("Budget variance by vendor",Plan("budget_variance","vendor",{}))]:
            plan=gemini_plan(question,"americas")
            if plan!=expected:
                raise AssertionError(f"Semantic mismatch: {question}: {plan}")
            local=execute_plan(db,expected,"americas")["rows"]
            cloud=query_bigquery(plan,"americas",project,dataset)["rows"]
            assert len(local)==len(cloud)
            for a,b in zip(local,cloud):
                assert a[:-1]==b[:-1] and abs(float(a[-1])-float(b[-1]))<.01
            print("PASS:",question)
        try:
            gemini_plan("Show vendor spend in EMEA","americas")
        except QueryRejected:
            print("PASS: unauthorized explicit region rejected")
        else:
            raise AssertionError("Unauthorized request was not rejected by model/validator")
if __name__=="__main__":
    main()
