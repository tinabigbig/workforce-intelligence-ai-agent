# Workforce Intelligence & Governed AI Analytics Agent

Independent portfolio project using entirely synthetic workforce data. Not affiliated with Google or Alphabet and does not contain employer, client or personal information.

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

The optional BigQuery adapter uses named query parameters and a 100 MB maximum-bytes-billed cap. Create a dedicated synthetic dataset/table matching workforce/data.py, configure Application Default Credentials and grant least-privilege read/query permissions, then call workforce.bigquery_backend.query_bigquery. Cloud deployment, IAM and real API evaluation require your credentials and are not verified by offline CI.

## Evaluation

```bash
python -m pytest -v
```

The suite includes 60 aggregate golden comparisons (15 metrics × 4 roles) against independent Python calculations, grouped and filtered result checks, deterministic grain checks and adversarial plan/parser tests. These evaluate a bounded offline grammar, not open-ended Gemini accuracy or production security. See the Actions tab for actual CI status. No invented accuracy or cost savings are reported.

## Next steps

Add dbt staging/marts and warehouse integration tests, authenticated server-side access, multi-metric/time-series intents, cost forecasting with temporal backtests, and a held-out human-authored Gemini evaluation set. The present scope is a runnable local MVP rather than an enterprise deployment.
