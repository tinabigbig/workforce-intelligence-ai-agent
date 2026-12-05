# Workforce Intelligence & Governed AI Analytics Agent

Independent portfolio project using entirely synthetic workforce data. Not affiliated with Google or Alphabet and does not contain employer, client or personal information.

## Verified results (December 5, 2026)

- 1,613 synthetic worker-month records, 180 distinct workers and CAD 15,756,162 in annual labour spend.
- [CI run 5](https://github.com/tinabigbig/workforce-intelligence-ai-agent/actions/runs/47578058472): 108 Python tests passed in 6.35 seconds, all 13 dbt data tests passed, and all three dbt models built successfully.
- Live Gemini and BigQuery end-to-end smoke test: three supported natural-language questions returned the expected semantic plans and warehouse results; one explicit out-of-scope region request was rejected. All four cases passed in the user-executed Cloud Shell retest.
- Forecasting: the naive one-month baseline had the lowest WAPE on six synthetic holdout months (17.35% headcount; 19.34% spend).
- Cost sensitivity: the stated assumptions yield CAD 1,226,858.72 in hypothetical net savings (7.79%); no realized savings are claimed.

See [evaluation evidence and limitations](docs/evaluation.md). The Streamlit interface currently executes against DuckDB; live BigQuery is tested through the Python backend and cloud smoke script.

## Business problem

Leaders need consistent answers about workforce cost, staffing, productivity and budget variance without exposing worker-level records. This project demonstrates a bounded semantic layer, natural-language query planning, parameterized SQL compilation, role-scoped aggregate access and reproducible evaluation.

## Quick start (no API key or cloud account)

```bash
python -m venv .venv
# Activate the environment for your operating system.
pip install -r requirements.txt
python -m pytest -v
python -m workforce.data
streamlit run app.py
```

Try **vendor spend by department**, **headcount in 2025-06**, **budget variance by vendor**, or **productivity for Engineering**. The offline parser accepts a constrained vocabulary and rejects unsupported questions; it is not a general LLM. The Streamlit app shows the metric definition, scoped results, chart, generated SQL and bound parameters.

## Architecture

Question → offline parser or Gemini JSON plan → metric/dimension/filter allowlists → mandatory regional scope → parameterized SQL → read-only DuckDB → result table and Altair chart.

The metric registry in workforce/metrics.py defines 15 measures, including spend, budget variance, distinct active workers, FTE-months and weighted hourly rate. Headcount is distinct workers during the selected period, not month-end headcount; it is non-additive across time. The synthetic table has one row per active worker-month. All monetary amounts are CAD; the calendar is 2025.

## Security design and limitations

The model cannot supply executable SQL. Only a validated structured plan is compiled from trusted expressions. The compiler always injects an authorized region filter; requested filters cannot expand it. SQL values are bound, and DuckDB uses read-only mode with external access disabled. Unknown roles, metrics, dimensions and filter values are denied.

The role picker is a simulated identity for a local demo, not a production authentication mechanism. Real deployment needs authenticated server-side roles, warehouse IAM, row-level policies, restricted service accounts, audit logs, rate limits, suppression of small groups, and privacy review. The LLM may still misunderstand intent even when the plan is valid. Only synthetic data is appropriate for the demo.

## Optional Gemini and BigQuery

Install requirements-cloud.txt. Set GEMINI_API_KEY and GEMINI_MODEL in your shell using a model available to your account; select Gemini mode in the dashboard. It generates a strict JSON plan and does not receive raw database records. Never commit credentials. Live Gemini results are not part of the offline benchmark.

The optional BigQuery adapter uses named query parameters and a 100 MB maximum-bytes-billed cap. Create a dedicated synthetic dataset/table matching workforce/data.py, configure Application Default Credentials and grant least-privilege read/query permissions, then call workforce.bigquery_backend.query_bigquery. The separate cloud smoke script has been validated in an authorized Cloud Shell session. Cloud IAM and production identity enforcement are not verified by these tests.

## Evaluation

```bash
python -m pytest -v
```

The suite includes 60 aggregate golden comparisons (15 metrics × 4 roles) against independent Python calculations, grouped and filtered result checks, deterministic grain checks and adversarial plan/parser tests. These evaluate a bounded offline grammar, not open-ended Gemini accuracy or production security. See the Actions tab for actual CI status. No invented accuracy or cost savings are reported.

## Next steps

The extended implementation includes dbt staging/marts, temporal backtests and scenario analysis. Live cloud smoke testing is complete. Remaining production work includes authenticated server-side access, independent warehouse-level enforcement and a larger held-out open-ended Gemini evaluation. The present scope is a cloud-validated portfolio MVP rather than an enterprise deployment.

## Extended planning and dbt

Install requirements-dev.txt, run python -m workforce.data, then set WORKFORCE_DB to the absolute path of workforce.duckdb. Run dbt build --project-dir dbt --profiles-dir dbt. The staging and marts validate worker-month uniqueness, field validity and spend reconciliation. The interactive app includes scoped monthly trends, three forecasting baselines and cost sensitivity. Run python -m scripts.evaluate for measured backtests. See [evaluation protocol](docs/evaluation.md) and [cloud setup](docs/cloud_setup.md). The query engine still reads the source worker-month table; dbt marts are separate analytical outputs rather than the active query backend.

## Product demonstration

A separate [browser screenshot workflow](https://github.com/tinabigbig/workforce-intelligence-ai-agent/actions/workflows/screenshots.yml) runs the actual Streamlit application with synthetic data and captures the query result and planning sections. Download the screenshots artifact from a successful run. The browser workflow does not require cloud credentials or execute live cloud queries. To run it locally, install playwright, install its Chromium browser, start Streamlit on port 8501, then run python -m scripts.capture_demo.
