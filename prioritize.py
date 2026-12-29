"""Which endpoints to automate first: risk = impact x (usage + change). Edit endpoints.json, not this file."""
import json
rows = sorted(json.load(open("endpoints.json")), key=lambda e: -e["impact"] * (e["usage"] + e["change"]))
print("| # | endpoint | risk | impact | usage | change | auth |\n|---|---|---|---|---|---|---|")
for i, e in enumerate(rows, 1):
    print(f"| {i} | {e['endpoint']} | {e['impact'] * (e['usage'] + e['change'])} | {e['impact']} | {e['usage']} | {e['change']} | {'yes' if e['auth'] else 'no'} |")
