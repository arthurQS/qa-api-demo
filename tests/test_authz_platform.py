"""AUTHORIZATION (what may you do?) against a platform model with roles and tenants.
The same matrix runs against the real platform by setting PLATFORM_BASE_URL (then the stub is not used).
shortcut: the stub is my model of the rules, not the company's product; upgrade by pointing PLATFORM_BASE_URL at a test tenant set."""
import os, pathlib, sys, pytest, requests
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from mocks.platform_stub import start

# (who, method, path, allowed statuses, why it matters)
MATRIX = [
    ("tok-dealer-a", "GET", "/vehicles/VIN-A1", (200,), "dealer reads own vehicle"),
    ("tok-dealer-a", "PUT", "/vehicles/VIN-A1", (200,), "dealer edits own vehicle"),
    ("tok-dealer-a", "GET", "/vehicles/VIN-B1", (403, 404), "BOLA: dealer A must not read dealer B"),
    ("tok-dealer-a", "PUT", "/vehicles/VIN-B1", (403, 404), "BOLA: dealer A must not edit dealer B"),
    ("tok-crm-a", "GET", "/vehicles/VIN-A1", (200,), "crm reads own tenant"),
    ("tok-crm-a", "PUT", "/vehicles/VIN-A1", (403,), "role: crm is read-only"),
    ("tok-crm-a", "GET", "/vehicles/VIN-B1", (403, 404), "BOLA: crm must not read another tenant"),
    ("tok-crm-a", "GET", "/oem/recalls", (403,), "role: OEM-only endpoint"),
    ("tok-dealer-a", "GET", "/oem/recalls", (403,), "role: dealer cannot use OEM endpoint"),
    ("tok-oem", "GET", "/oem/recalls", (200,), "oem uses OEM endpoint"),
    ("tok-oem", "PUT", "/vehicles/VIN-A1", (403,), "role: oem cannot edit dealer data"),
]

def mismatches(base):
    bad = []
    for tok, method, path, ok, why in MATRIX:
        r = requests.request(method, base + path, headers={"Authorization": f"Bearer {tok}"}, timeout=5)
        if r.status_code not in ok: bad.append(f"{why}: {method} {path} as {tok} -> {r.status_code}, expected {ok}")
    return bad

@pytest.fixture(scope="module")
def platform():
    real = os.getenv("PLATFORM_BASE_URL")
    if real: yield real; return
    srv, url = start(); yield url; srv.shutdown()

@pytest.mark.p0
@pytest.mark.parametrize("tok,method,path,ok,why", MATRIX, ids=[m[4] for m in MATRIX])
def test_authorization_matrix(platform, tok, method, path, ok, why):
    r = requests.request(method, platform + path, headers={"Authorization": f"Bearer {tok}"}, timeout=5)
    assert r.status_code in ok, why

@pytest.mark.p0
@pytest.mark.parametrize("hdr", [{}, {"Authorization": "Bearer nope"}], ids=["no token", "invalid token"])
def test_unauthenticated_is_401_not_403(platform, hdr):
    assert requests.get(platform + "/vehicles/VIN-A1", headers=hdr, timeout=5).status_code == 401

@pytest.mark.p1
@pytest.mark.skipif(bool(os.getenv("PLATFORM_BASE_URL")), reason="self-check of the tests, model only")
def test_matrix_detects_a_broken_ownership_check():
    """Proves the matrix is not decorative: a stub without the ownership check must be caught."""
    srv, url = start(broken=True)
    try: found = mismatches(url)
    finally: srv.shutdown()
    assert any("BOLA" in m for m in found) and len(found) >= 3
