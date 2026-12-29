"""Evaluates AI-proposed test candidates against the real API BEFORE they enter the suite.
confirmed      = API behaves as the AI expected                     -> candidate to keep (human reviews)
defect         = API returns 200/5xx where a 4xx was expected        -> real finding, log + strict xfail
wrong-premise  = AI expected a status the API never uses (e.g. 422)  -> discard/fix the candidate (false positive)
Safety: only POST candidates can create data; anything that returns 200 is deleted right away."""
import json, pathlib, sys, requests
B = "https://restful-booker.herokuapp.com"; H = {"Content-Type": "application/json", "Accept": "application/json"}
tok = requests.post(f"{B}/auth", json={"username": "admin", "password": "password123"}, headers=H, timeout=15).json()["token"]
rows = []
for c in json.loads((pathlib.Path(__file__).parent / "candidates.json").read_text()):
    r = requests.request(c["method"], B + c["path"], json=c["body"], headers=H, timeout=15)
    if c["method"] == "POST" and r.status_code == 200:
        requests.delete(f"{B}/booking/{r.json()['bookingid']}", headers={"Cookie": f"token={tok}"}, timeout=15)
    verdict = "confirmed" if r.status_code == c["expect"] else ("defect" if c["expect"] == 400 and r.status_code in (200, 500) else "wrong-premise")
    rows.append((c["id"], c["why"], c["expect"], r.status_code, verdict))
print("| id | scenario | expected | actual | verdict |\n|---|---|---|---|---|")
for r in rows: print("| " + " | ".join(map(str, r)) + " |")
n = len(rows); ok = sum(r[4] != "wrong-premise" for r in rows)
print(f"\nuseful candidates: {ok}/{n} ({ok/n:.0%}); defects found: {sum(r[4]=='defect' for r in rows)}; discarded: {n-ok}")
sys.exit(0)
