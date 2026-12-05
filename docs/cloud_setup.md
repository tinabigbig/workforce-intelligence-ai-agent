# Optional live cloud validation

Only use a dedicated synthetic-data project. Cloud usage may incur charges; obtain authorization and configure budgets before testing. Do not paste credentials into chat or commit them.

1. Install requirements-cloud.txt and authenticate locally using authorized Google Cloud Application Default Credentials.
2. Set BQ_PROJECT and BQ_DATASET in the shell. Create a dedicated dataset and table workforce with fields worker_id, month, region, department, vendor, contract_end as STRING; hours, rate, budget, completed as FLOAT64.
3. Run python -m scripts.export_cloud_data, load the CSV into that table with one header row skipped and the explicit schema above. Confirm it is the sole fixture, not appended twice.
4. Set GEMINI_API_KEY and GEMINI_MODEL using a model available to your account.
5. Run python -m scripts.cloud_smoke. It checks three live semantic plans and SQL results against DuckDB, plus an unauthorized request. A semantically wrong but syntactically valid model response fails the test.
6. Record actual pass/fail results without keys, tokens or sensitive prompts. Delete the dedicated synthetic resources when no longer required.

The adapter sets maximum_bytes_billed to 100 MB per query. This does not cap all cloud charges. Use independent IAM and row access policies before any real data deployment. The current app's simulated role picker is not authentication.
