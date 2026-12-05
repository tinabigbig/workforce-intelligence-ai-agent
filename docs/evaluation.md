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
