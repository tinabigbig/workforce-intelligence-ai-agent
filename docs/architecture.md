# Design notes

## Grain and business definitions
One record per synthetic active worker per month. A worker has one vendor, region and department throughout this simulated year. Spend = hours × rate. Budget = 150 × rate per active month. Output is simulated completed work units. No actual contract fees, employee data, or causal business effects are represented.

## Trust boundary
Untrusted natural language or Gemini JSON is translated into a typed plan. Only one predefined measure and optional grouping is supported. The role is supplied outside the plan; the allowlist and compiler inject a mandatory scope. Raw SQL is never accepted. The offline parser is conservative and may reject valid paraphrases. This is preferable to silently dropping an unknown date or dimension.

## Testing strategy
Reference calculations use synthetic Python records independently of generated SQL. Grouped checks validate aggregation and scope. Negative cases test invalid roles, injection-like values, unsafe requests and model plan fields. Cloud integration tests and real identity enforcement remain future work.

## Production considerations
Use managed identity, IAM and authorized views or row policies as independent enforcement. Avoid small-cell disclosure, preserve audit trails without storing sensitive prompts, apply query budgets and validate semantic answers using held-out questions. Do not make employment decisions based on the synthetic data.
