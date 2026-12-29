"""Stand-in for an unavailable downstream (e.g. a DMS). Stdlib only, so the CI needs no extra tool.
Behaviour is driven by contracts/dms_vehicle.json, the same file the real-sandbox nightly test checks."""
import json, pathlib, threading
from http.server import BaseHTTPRequestHandler, HTTPServer

CONTRACT = json.loads((pathlib.Path(__file__).parent.parent / "contracts" / "dms_vehicle.json").read_text())

class Stub(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        for case in CONTRACT["interactions"]:
            if self.path == case["request"]["path"]:
                self.send_response(case["response"]["status"]); self.send_header("Content-Type", "application/json"); self.end_headers()
                self.wfile.write(json.dumps(case["response"]["body"]).encode()); return
        self.send_response(404); self.end_headers()

def start():
    srv = HTTPServer(("127.0.0.1", 0), Stub)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_port}"
