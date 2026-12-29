"""AUTHENTICATION matrix (who are you?): every protected endpoint x credential. Authorization (what may you do?) lives in test_authz_platform.py."""
import pytest
from conftest import BASE

NONE, INVALID, EXPIRED_STYLE, VALID = None, "invalid", "0123456789abcde", "valid"
# method -> expected status per credential. Valid-token success codes are checked in test_booking_api (persistence).
MATRIX = [("PUT", c, 403) for c in (NONE, INVALID, EXPIRED_STYLE)] + \
         [("PATCH", c, 403) for c in (NONE, INVALID, EXPIRED_STYLE)] + \
         [("DELETE", c, 403) for c in (NONE, INVALID, EXPIRED_STYLE)]

@pytest.mark.p0
@pytest.mark.parametrize("method,cred,expected", MATRIX, ids=lambda v: str(v))
def test_protected_endpoints_reject_bad_credentials(api, booking, payload, method, cred, expected):
    hdr = {"Cookie": f"token={cred}"} if cred else {}
    r = api.request(method, f"{BASE}/booking/{booking}", json=payload, headers=hdr, timeout=15)
    assert r.status_code == expected
    assert api.get(f"{BASE}/booking/{booking}", timeout=15).json()["firstname"] == payload["firstname"]  # not modified

@pytest.mark.p0
def test_token_is_not_accepted_via_query_string(api, booking, token):
    assert api.delete(f"{BASE}/booking/{booking}?token={token}", timeout=15).status_code == 403

@pytest.mark.p0
def test_public_endpoints_need_no_auth(api, booking):
    assert api.get(f"{BASE}/booking/{booking}", timeout=15).status_code == 200
    assert api.get(f"{BASE}/ping", timeout=15).status_code == 201
