"""Contract-driven testing for a downstream we cannot rely on. Same contract file feeds the mock (CI, fast)
and the real sandbox (nightly, detects mock drift)."""
import json, os, pathlib, sys, pytest
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from mocks.downstream_stub import start
from integration.adapter import get_vehicle, DmsUnavailable

CONTRACT = json.loads((pathlib.Path(__file__).parent.parent / "contracts" / "dms_vehicle.json").read_text())

@pytest.fixture(scope="module")
def dms():
    real = os.getenv("DMS_BASE_URL")  # set only in the nightly job against the real sandbox
    if real: yield real; return
    srv, url = start(); yield url; srv.shutdown()

@pytest.mark.p0
def test_adapter_maps_vehicle(dms):
    v = get_vehicle(dms, "VIN123")
    assert {"vin", "make", "model", "year"} <= v.keys() and v["vin"] == "VIN123"

@pytest.mark.p0
def test_adapter_handles_not_found(dms):
    assert get_vehicle(dms, "UNKNOWN") is None

@pytest.mark.p0
@pytest.mark.skipif(bool(os.getenv("DMS_BASE_URL")), reason="outage is only simulated on the mock")
def test_adapter_degrades_when_downstream_is_down(dms):
    with pytest.raises(DmsUnavailable):
        get_vehicle(dms, "TIMEOUT")

@pytest.mark.p1
def test_contract_file_is_well_formed():
    assert all({"request", "response"} <= i.keys() and isinstance(i["response"]["status"], int) for i in CONTRACT["interactions"])
