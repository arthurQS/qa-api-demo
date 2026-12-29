"""One-page KPI snapshot from the JUnit report + endpoints.json + contracts/. Append the JSON line to a history file for trends.
shortcut: coverage = declared-vs-tested by name match, upgrade to OpenAPI diff when a real spec is available."""
import json, pathlib, re, sys, xml.etree.ElementTree as ET
root = ET.parse(sys.argv[1]).getroot(); cases = list(root.iter("testcase"))
bad = [c for c in cases if c.find("failure") is not None or c.find("error") is not None]
skipped = [c for c in cases if c.find("skipped") is not None]
dur = sum(float(c.get("time", 0)) for c in cases)
src = "".join(p.read_text() for p in pathlib.Path("tests").glob("test_*.py"))
eps = [e["endpoint"] for e in json.load(open("endpoints.json"))]
tested = [e for e in eps if re.search(re.escape(e.split()[1].split("{")[0].rstrip("/") or "/ping"), src) and e.split()[0].lower() in src.lower()]
k = {"tests": len(cases), "pass_rate": round(1 - len(bad) / len(cases), 3), "failed": len(bad), "skipped": len(skipped),
     "known_defects_tracked": sum(c.find("skipped") is not None and "xfail" in (c.find("skipped").get("type", "") + c.find("skipped").get("message", "")).lower() for c in cases) or None,
     "duration_s": round(dur, 1), "api_coverage": f"{len(tested)}/{len(eps)}", "contract_interactions": len(json.load(open("contracts/dms_vehicle.json"))["interactions"])}
print(json.dumps(k)); 
