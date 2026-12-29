"""Order = risk priority: auth + write endpoints first (P0), reads/edge cases after (P1)."""
import pytest, requests
from conftest import BASE, HDR

# ---- Happy path + contract ------------------------------------------------
@pytest.mark.p0
def test_create_booking_matches_contract(api, payload, valid_schema, token):
    r = api.post(f"{BASE}/booking", json=payload, timeout=15)
    try:
        assert r.status_code == 200
        valid_schema("create_response.json", r.json())
    finally:  # cleanup of own data
        if r.status_code == 200:
            api.delete(f"{BASE}/booking/{r.json()['bookingid']}", headers={"Cookie": f"token={token}"}, timeout=15)

@pytest.mark.p0
def test_get_booking_matches_contract(api, booking, payload, valid_schema):
    r = api.get(f"{BASE}/booking/{booking}", timeout=15)
    assert r.status_code == 200
    valid_schema("booking.json", r.json())
    assert r.json()["firstname"] == payload["firstname"]  # persisted, not just 200

# ---- Auth / authz ---------------------------------------------------------
@pytest.mark.p0
def test_delete_without_token_is_forbidden(api, booking):
    assert api.delete(f"{BASE}/booking/{booking}", timeout=15).status_code == 403
    assert api.get(f"{BASE}/booking/{booking}", timeout=15).status_code == 200  # still there

@pytest.mark.p0
def test_update_with_invalid_token_is_forbidden(api, booking, payload):
    r = api.put(f"{BASE}/booking/{booking}", json=payload, headers={"Cookie": "token=invalid"}, timeout=15)
    assert r.status_code == 403

@pytest.mark.p0
def test_update_with_valid_token_persists(api, booking, payload, token):
    payload["firstname"] = "Changed"
    r = api.put(f"{BASE}/booking/{booking}", json=payload, headers={"Cookie": f"token={token}"}, timeout=15)
    assert r.status_code == 200
    assert api.get(f"{BASE}/booking/{booking}", timeout=15).json()["firstname"] == "Changed"

@pytest.mark.p0
def test_auth_bad_credentials_issue_no_token():
    r = requests.post(f"{BASE}/auth", json={"username": "admin", "password": "wrong"}, headers=HDR, timeout=15)
    assert "token" not in r.json()

# ---- Negative path --------------------------------------------------------
@pytest.mark.p1
def test_get_unknown_booking_is_404(api):
    assert api.get(f"{BASE}/booking/99999999", timeout=15).status_code == 404

# FINDING: API answers 500 on invalid input (should be 400). Tracked as known defect;
# strict xfail turns green->red the day it is fixed, so the expectation gets updated.
@pytest.mark.p1
@pytest.mark.xfail(strict=True, reason="DEFECT: invalid payload returns 500 instead of 400")
def test_create_with_missing_fields_is_client_error(api):
    assert api.post(f"{BASE}/booking", json={"firstname": "A"}, timeout=15).status_code == 400

# FINDING: bad credentials return 200 + {"reason": ...} instead of 401.
@pytest.mark.p1
@pytest.mark.xfail(strict=True, reason="DEFECT: bad credentials return 200 instead of 401")
def test_auth_bad_credentials_status_is_401():
    r = requests.post(f"{BASE}/auth", json={"username": "admin", "password": "wrong"}, headers=HDR, timeout=15)
    assert r.status_code == 401
