# Case study requirement -> evidence
| Brief item | Where it is covered |
|---|---|
| Lifecycle: planning/test design | `endpoints.json`, `prioritize.py`, slide 2 |
| Automation implementation, API strategy | `tests/`, `conftest.py`, `docs/FRAMEWORK.md` |
| Contract testing | `schemas/`, `contracts/dms_vehicle.json`, `tests/test_contract_downstream.py` |
| CI/CD integration + quality gate | `.github/workflows/qa.yml`, `quality_gate.py` (green and red runs) |
| Monitoring & reporting | `kpi_report.py`, step summary, artifacts, nightly |
| Continuous improvement | strict xfail, nightly drift detection, monthly AI/KPI review |
| Balance API/contract/integration/E2E | slide 2 pyramid; E2E intentionally only through the adapter/stub layer |
| Authentication strategy | `tests/test_authn_matrix.py` (public API) |
| Authorization strategy (roles, tenant isolation) | `tests/test_authz_platform.py` on `mocks/platform_stub.py`, with a self-check that a broken ownership rule is detected. Model, not the real product |
| Unavailable dependencies | `mocks/`, `contracts/`, nightly real run (`DMS_BASE_URL`) |
| AI in QA (2 examples + evaluation) | `ai/evaluate.py`, `ai/triage.py`, `docs/AI_GUIDELINES.md` |
| KPIs + leadership communication | `kpi_report.py`, slide 4 |
| Coaching 6 months, handover, docs, runbooks | slide 5, `docs/*` |
| Bonus: multi-team, standardisation, scale | slide 7 backup |
| Bonus: GDPR, API security | `testdata.py`, `ai/triage.py` redaction, `tests/test_negative_security.py` |
| Demo: prioritisation, happy, negative, auth, schema, CI, gate | all of the above |
