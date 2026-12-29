"""AI use #2: failure triage. Builds a REDACTED prompt from the JUnit report (tokens/emails stripped) for an LLM.
The LLM suggests a root-cause category; a human confirms. Redaction first = no secrets/PII leave the pipeline."""
import re, sys, xml.etree.ElementTree as ET
def redact(t): return re.sub(r"(token=|Bearer\s+)[\w.-]+|[\w.+-]+@[\w-]+\.[\w.]+", r"\1<redacted>", t)
fails = [(c.get("classname", "") + "::" + c.get("name", ""), (c.find("failure") if c.find("failure") is not None else c.find("error")).get("message", ""))
         for c in ET.parse(sys.argv[1]).getroot().iter("testcase") if c.find("failure") is not None or c.find("error") is not None]
if not fails: print("no failures"); sys.exit(0)
print("Classify each failure as one of: product-defect | contract-change | test-defect | environment/flaky. Give evidence, 1 line each.\n")
for n, m in fails: print(f"- {n}: {redact(m)[:300]}")
