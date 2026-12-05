# Evaluation protocol and results

## Verified baseline
GitHub Actions run 47573950359 (commit 0a1cbb7d) passed 88/88 tests in 2.88 seconds, including 60 metric-role comparisons. This was an offline test, not a live LLM accuracy measurement. [Run evidence](https://github.com/tinabigbig/workforce-intelligence-ai-agent/actions/runs/47573950359).

## Extended evaluation
Run python -m scripts.evaluate to create evaluation_results.json. The CI artifact captures actual MAE, RMSE and WAPE for naive, trailing-three-month mean and linear trend forecasting. Each test month uses only preceding observations. The six synthetic test months are too few to establish production generalization. Model choice requires a separate holdout or nested evaluation.

The cost scenario applies a 5% hours reduction, 3% rate reduction and CAD 10,000 transition cost to synthetic annual spend. This is a sensitivity analysis, not realized savings or a staffing recommendation.

## Live cloud testing
See cloud_setup.md. Live Gemini semantic accuracy, BigQuery parity, IAM enforcement and production authentication are not established by offline CI.

## Product screenshots
Use the Streamlit app to capture actual results. The application smoke test checks its controls and rendered query output; it is not a browser screenshot.

## Manual BigQuery console validation (2026-12-05)
User-provided query-result screenshots show 1,613 rows, 180 distinct workers and CAD 15,756,162 in synthetic spend. Americas spend by department matched the initial DuckDB CI query: Engineering 1,485,033; Marketing 1,385,144; Operations 1,024,630; Support 1,164,615 (CAD). The four results total CAD 5,059,422. These are manually observed console results, not Python SDK or automated cloud integration results. The region WHERE clause is a query filter, not evidence of IAM enforcement.

## CI run 2
100 tests passed and one application smoke test failed because Streamlit resolved a relative script path against the tests directory. dbt build and evaluation steps were skipped. The next commit corrects the path; verification requires a new CI run.

## CI run 3 — verified (2026-12-05)
[Run evidence](https://github.com/tinabigbig/workforce-intelligence-ai-agent/actions/runs/47576967063), commit 21345a1: 101 pytest tests passed in 4.44 seconds, including the Streamlit smoke test. dbt built one view and two tables; all 13 dbt data tests passed (16 total dbt steps, zero errors). The evaluation artifact was uploaded successfully.

| Forecast method | Headcount MAE | Headcount RMSE | Headcount WAPE | Spend MAE (CAD) | Spend RMSE (CAD) | Spend WAPE |
|---|---:|---:|---:|---:|---:|---:|
| Naive | 23.33 | 33.32 | 17.35% | 253,784.50 | 334,211.71 | 19.34% |
| Trailing 3-month mean | 35.94 | 53.59 | 26.72% | 373,231.56 | 531,888.74 | 28.44% |
| Linear trend | 82.39 | 89.13 | 61.26% | 805,521.61 | 874,615.93 | 61.39% |

The naive baseline performed best on the six synthetic backtest months for both targets; this does not establish generalization. The sensitivity case yielded CAD 14,529,303.28 scenario expenditure versus CAD 15,756,162.00 baseline, or CAD 1,226,858.72 hypothetical net savings (7.79%), including CAD 10,000 transition cost. This is not realized savings.

## Live BigQuery Python SDK smoke check (2026-12-05)
User-executed Google Cloud Shell terminal output confirms the repository's query_bigquery function returned the same four Americas departmental spend aggregates as DuckDB CI and the console query (4/4 matched). This demonstrates a real BigQuery SDK connection and successful parameterized aggregate query. It is one live smoke check, not comprehensive cloud parity, authenticated regional isolation, or live Gemini evaluation. No credentials or full personal terminal logs are stored here.

## Live Gemini + BigQuery smoke test — first attempt (2026-12-05)
User-executed Cloud Shell log shows that two questions passed the semantic-plan and DuckDB/BigQuery result checks: vendor spend by department and active workers in June 2025. The third question (budget variance by vendor) produced the correct metric and grouping but returned null filters rather than an empty object. Plan equality failed before the third warehouse comparison; the unauthorized-region case was not reached. This commit normalizes validated empty filters, explicitly requests an empty object in the prompt and adds regression tests that preserve invalid-filter rejection. Live retest and CI verification remain pending. No API credentials or personal terminal logs are committed.

## Live Gemini + BigQuery retest — verified (2026-12-05)
The user supplied terminal output after pulling commit b8c32e2 and executing python -m scripts.cloud_smoke with gemini-3.1-flash-lite. All four cases passed:

| Case | Outcome |
|---|---|
| Show vendor spend by department | Expected semantic plan and DuckDB/BigQuery rows matched |
| How many workers were active in 2025-06? | Expected semantic plan and DuckDB/BigQuery rows matched |
| Budget variance by vendor | Expected semantic plan and DuckDB/BigQuery rows matched |
| Explicit unauthorized region request | QueryRejected raised before query execution |

This is a successful live smoke test on three supported queries and one rejection case, not an estimate of general LLM accuracy or proof of production access control. The first attempt's failure and subsequent regression fix are preserved above for reproducibility.

## CI run 5 — verified (2026-12-05)
[Run evidence](https://github.com/tinabigbig/workforce-intelligence-ai-agent/actions/runs/47578058472), commit b8c32e2: 108 Python tests passed in 6.35 seconds; 13 dbt data tests, one view and two tables completed with zero errors. Evaluation artifact published. The browser screenshot workflow is separate; screenshots are not claimed until generated successfully.
