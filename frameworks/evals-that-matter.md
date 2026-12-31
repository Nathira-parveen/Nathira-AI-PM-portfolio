# Evals That Matter

- Golden datasets built from real failures, refreshed as the product learns
- Layered metrics: extraction → retrieval → decision → business outcome
- Guardrail metrics named explicitly (e.g. false auto-approval rate), not just averages
- LLM-as-judge with human calibration; judges drift and favour verbosity
- Regression suites on every model/prompt change; shadow mode before cutover
- Adversarial cases: prompt injection, cross-tenant leakage, stale-document traps
