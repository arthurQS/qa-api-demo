"""Negative + API-security checks. Real defects are strict xfail: tracked, and they flip red when fixed."""
import pytest
from conftest import BASE, HDR
from testdata import booking_payload

@pytest.mark.p1
def test_malformed_json_is_400(api):
    assert api.post(f"{BASE}/booking", data="{bad", timeout=15).status_code == 400

@pytest.mark.p1
@pytest.mark.parametrize("bad", [0, -1, "abc", "99999999"], ids=repr)
def test_nonexistent_or_invalid_ids_are_not_served(api, bad):
    assert api.get(f"{BASE}/booking/{bad}", timeout=15).status_code in (404, 400)

@pytest.mark.p1
def test_filter_injection_returns_no_data(api):
    r = api.get(f"{BASE}/booking", params={"firstname": "' OR 1=1--"}, timeout=15)
    assert r.status_code == 200 and r.json() == []

@pytest.mark.p1
@pytest.mark.xfail(strict=True, reason="DEFECT: X-Powered-By: Express disclosed")
def test_framework_disclosure_defect(api):
    assert "x-powered-by" not in {k.lower() for k in api.get(f"{BASE}/ping", timeout=15).headers}

@pytest.mark.p1
@pytest.mark.xfail(strict=True, reason="DEFECT: totalprice='abc' accepted (200), no type validation")
def test_wrong_type_is_rejected(api, token):
    r = api.post(f"{BASE}/booking", json=booking_payload(totalprice="abc"), timeout=15)
    if r.status_code == 200:  # defect let it through: remove the record we created
        api.delete(f"{BASE}/booking/{r.json()['bookingid']}", headers={"Cookie": f"token={token}"}, timeout=15)
    assert r.status_code == 400

@pytest.mark.p1
@pytest.mark.xfail(strict=True, reason="DEFECT: missing bookingdates -> 500")
def test_missing_required_nested_field_is_400(api):
    p = booking_payload(); p.pop("bookingdates")
    assert api.post(f"{BASE}/booking", json=p, timeout=15).status_code == 400

@pytest.mark.p1
@pytest.mark.xfail(strict=True, reason="DEFECT: unsupported Content-Type -> 500 (expected 415/400)")
def test_wrong_content_type_is_client_error(api):
    r = api.post(f"{BASE}/booking", data="x", headers={"Content-Type": "text/plain"}, timeout=15)
    assert r.status_code in (400, 415)

@pytest.mark.p1
@pytest.mark.xfail(strict=True, reason="DEFECT (mass assignment): unknown field isAdmin silently accepted (200) instead of rejected")
def test_unknown_fields_are_not_accepted(api, token):
    r = api.post(f"{BASE}/booking", json=booking_payload(isAdmin=True), timeout=15)
    bid = r.json().get("bookingid")
    if bid:
        api.delete(f"{BASE}/booking/{bid}", headers={"Cookie": f"token={token}"}, timeout=15)
    assert r.status_code == 400

@pytest.mark.p1
def test_script_payload_is_stored_verbatim_so_consumers_must_encode(api, token):
    """Not a server defect for a JSON API, but a consumer risk: documents that output encoding is the client's job."""
    r = api.post(f"{BASE}/booking", json=booking_payload(firstname="<script>x</script>"), timeout=15)
    bid = r.json()["bookingid"]
    try:
        assert api.get(f"{BASE}/booking/{bid}", timeout=15).headers["Content-Type"].startswith("application/json")
    finally:
        api.delete(f"{BASE}/booking/{bid}", headers={"Cookie": f"token={token}"}, timeout=15)

# Found through the AI-candidate evaluation (ai/evaluate.py): business-rule validation is missing.
@pytest.mark.p1
@pytest.mark.parametrize("over,why", [
    ({"bookingdates": {"checkin": "2026-02-01", "checkout": "2026-01-01"}}, "checkout before checkin"),
    ({"totalprice": -5}, "negative price")], ids=lambda v: v if isinstance(v, str) else "")
@pytest.mark.xfail(strict=True, reason="DEFECT: business rules not validated (accepted with 200)")
def test_business_rules_are_validated(api, token, over, why):
    r = api.post(f"{BASE}/booking", json=booking_payload(**over), timeout=15)
    if r.status_code == 200:
        api.delete(f"{BASE}/booking/{r.json()['bookingid']}", headers={"Cookie": f"token={token}"}, timeout=15)
    assert r.status_code == 400, why

@pytest.mark.p1
@pytest.mark.xfail(strict=True, reason="DEFECT: missing token answers 403, should be 401 (not authenticated)")
def test_missing_token_is_401(api, booking):
    assert api.delete(f"{BASE}/booking/{booking}", timeout=15).status_code == 401
