# API QA demo (Restful-Booker)
Run: `pip install pytest requests jsonschema && pytest --junitxml=report.xml && python quality_gate.py report.xml`
- `schemas/` contract (JSON Schema) · `tests/` P0 (blocks) / P1 (reported) · `quality_gate.py` blocks on P0 failure or pass rate < 90%
- Known API defects are strict `xfail` (tracked, flip red when fixed).
- Runs against BASE_URL (default public sandbox); tests create and clean their own data.
