# Operational runbook
| Symptom | Likely cause | Action |
|---|---|---|
| Gate BLOCKED, `failed_p0>0` | Real regression or contract change | Open the failing test, compare against `schemas/`. Contract change: talk to the provider team before touching the test |
| Only the nightly fails | Mock drift: real sandbox differs from `contracts/` | Update contract with the provider, then the mock |
| Many tests fail with timeouts/5xx on all endpoints | Environment/downstream down | Re-run once, check the sandbox. Do not edit tests. Report as environment, not product |
| One strict xfail now XPASS (red) | The defect was fixed | Remove the `xfail`, keep the test as a regression, close the defect |
| Flaky test | Shared data or timing | Isolate data in a fixture; never add sleeps; quarantine as `p1` with an owner and a date |
| New secrets/PII in a test or prompt | Policy break | Remove, rotate, use `testdata.py` synthetic data |
Escalation: failing gate not understood within 30 min -> pair with the framework owner.
