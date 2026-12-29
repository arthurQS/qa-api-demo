import json, os, pathlib, pytest, requests
from jsonschema import Draft7Validator
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT7
from testdata import booking_payload

BASE = os.getenv("BASE_URL", "https://restful-booker.herokuapp.com")
HDR = {"Content-Type": "application/json", "Accept": "application/json"}
SCHEMAS = pathlib.Path(__file__).parent.parent / "schemas"

def pytest_configure(config):
    for m in ("p0: blocks the release", "p1: reported, non-blocking", "nightly: hits the real sandbox, run on schedule"):
        config.addinivalue_line("markers", m)

@pytest.fixture(autouse=True)
def _priority(request, record_property):  # exposes p0/p1 in the JUnit XML for the gate
    for m in ("p0", "p1"):
        if request.node.get_closest_marker(m):
            record_property("priority", m)

@pytest.fixture(scope="session")
def api():
    s = requests.Session(); s.headers.update(HDR); s.base = BASE; s.timeout = 15
    return s

@pytest.fixture(scope="session")
def token(api):
    r = api.post(f"{BASE}/auth", json={"username": "admin", "password": "password123"}, timeout=15)
    assert r.status_code == 200 and "token" in r.json()
    return r.json()["token"]

@pytest.fixture
def valid_schema():
    def check(name, body):
        reg = Registry().with_resources(
            (f.name, Resource.from_contents(json.loads(f.read_text()), default_specification=DRAFT7)) for f in SCHEMAS.glob("*.json"))
        Draft7Validator(json.loads((SCHEMAS / name).read_text()), registry=reg).validate(body)
    return check

@pytest.fixture
def payload():
    return booking_payload()

@pytest.fixture
def booking(api, payload):  # own test data, cleaned up after use
    r = api.post(f"{BASE}/booking", json=payload, timeout=15)
    bid = r.json()["bookingid"]
    yield bid
    tok = requests.post(f"{BASE}/auth", json={"username": "admin", "password": "password123"}, headers=HDR, timeout=15).json()["token"]
    requests.delete(f"{BASE}/booking/{bid}", headers={"Cookie": f"token={tok}"}, timeout=15)
