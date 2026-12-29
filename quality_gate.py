"""Release gate: reads JUnit XML, exits 1 (blocks the build) on any P0 failure or pass rate < threshold."""
import sys, xml.etree.ElementTree as ET
xml, min_rate = sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 0.9
cases = ET.parse(xml).getroot().iter("testcase")
total = failed_p0 = bad = 0
for c in cases:
    total += 1
    if c.find("failure") is not None or c.find("error") is not None:
        bad += 1
        if any(p.get("name") == "priority" and p.get("value") == "p0" for p in c.iter("property")):
            failed_p0 += 1
rate = (total - bad) / total if total else 0
print(f"tests={total} failed={bad} failed_p0={failed_p0} pass_rate={rate:.0%} (min {min_rate:.0%})")
if failed_p0 or rate < min_rate or total == 0:
    print("QUALITY GATE: BLOCKED"); sys.exit(1)
print("QUALITY GATE: PASSED")
