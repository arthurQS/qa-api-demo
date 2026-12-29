# AI-assisted testing: rules
Where: (1) generate negative/edge candidates from the OpenAPI spec + requirements, (2) triage failures with redacted logs.
Never trust, always evaluate: run candidates with `python ai/evaluate.py` against a safe environment. Verdicts:
`confirmed` (keep after review), `defect` (log + strict xfail), `wrong-premise` (AI assumed behaviour the API never has: discard).
Acceptance checks: a generated test must fail when the behaviour is broken (mutate once to prove it), be deterministic, own and clean its data, and be reviewed in a PR.
Metrics: acceptance rate, false-positive rate, time saved. Review them monthly and drop uses that do not pay.
Privacy (GDPR): synthetic data only, `ai/triage.py` redacts tokens/emails, no production records in prompts, approved model endpoints only.
Example run on this repo: 7 candidates -> 6 useful (86%), 4 real defects found, 1 discarded.
