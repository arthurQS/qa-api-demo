# Framework guide
**Principle:** extend the existing framework, do not replace it. These pieces are additive and independent: adopt one at a time.

| Piece | Where | What it gives you |
|---|---|---|
| Risk-based priority | `endpoints.json`, `prioritize.py` | Which endpoint to automate next and why (impact x (usage+change)) |
| Contract | `schemas/`, `contracts/` | JSON Schema for the API, interaction file for downstreams |
| Tests | `tests/` | `p0` blocks the release, `p1` is reported |
| Authn matrix | `tests/test_authn_matrix.py` | Who are you? Credential x endpoint on the public API |
| Authz matrix | `tests/test_authz_platform.py`, `mocks/platform_stub.py` | What may you do? Roles and tenant isolation (BOLA) on a platform model; set `PLATFORM_BASE_URL` to run on a real one |
| Downstream stub | `mocks/` | Fast CI without the real dependency, driven by the same contract |
| Gate | `quality_gate.py` | Exit 1 on any P0 failure or pass rate < 90% |
| KPIs | `kpi_report.py` | One JSON line per run, append to history for trends |
| AI helpers | `ai/` | Evaluate AI-proposed tests; redacted failure triage |

## How to add an endpoint test
1. Add it to `endpoints.json`, run `python prioritize.py`.
2. Add the schema in `schemas/`; add a happy path (assert persistence with a follow-up GET) and a negative path.
3. Mark `p0` only if its failure must block a release. Own your data: create in a fixture, clean up in `finally`.
4. A real API defect becomes `xfail(strict=True)` with a `DEFECT:` reason, never a skipped or deleted test.

## Decisions (ADR summary)
- pytest + requests: lowest barrier for the current owner; no new runtime.
- Stdlib stub instead of a new tool: zero install in CI. Upgrade to WireMock/Pact when multiple providers need it.
- Gate on P0 + pass rate, not on 100%: stops flaky or low-risk noise from blocking releases.
- Strict xfail: known defects stay visible and flip red when fixed.
