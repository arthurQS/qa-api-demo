"""Model of a multi-tenant platform for AUTHORIZATION tests (the public API has no roles or ownership).
Roles: dealer (own tenant only, read+write), crm (own tenant, read only), oem (read all, OEM-only endpoints).
broken=True removes the ownership check on purpose, to prove the tests can detect a BOLA/IDOR flaw."""
import json, threading
from http.server import BaseHTTPRequestHandler, HTTPServer

TOKENS = {"tok-dealer-a": ("dealer", "A"), "tok-dealer-b": ("dealer", "B"), "tok-crm-a": ("crm", "A"), "tok-oem": ("oem", None)}
VEHICLES = {"VIN-A1": "A", "VIN-B1": "B"}

def make_handler(broken):
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a): pass
        def _send(self, code, body=None):
            self.send_response(code); self.send_header("Content-Type", "application/json"); self.end_headers()
            self.wfile.write(json.dumps(body or {}).encode())
        def _handle(self, method):
            auth = self.headers.get("Authorization", "")
            ident = TOKENS.get(auth.removeprefix("Bearer ")) if auth.startswith("Bearer ") else None
            if not ident: return self._send(401)                      # authentication
            role, tenant = ident
            if self.path == "/oem/recalls":
                return self._send(200) if role == "oem" and method == "GET" else self._send(403)
            vin = self.path.removeprefix("/vehicles/")
            if vin not in VEHICLES: return self._send(404)
            if method == "PUT" and role != "dealer": return self._send(403)   # role check
            if role != "oem" and not broken and VEHICLES[vin] != tenant: return self._send(403)  # ownership check
            if method == "PUT" and role == "oem": return self._send(403)
            return self._send(200, {"vin": vin})
        do_GET = lambda self: self._handle("GET")
        do_PUT = lambda self: self._handle("PUT")
    return H

def start(broken=False):
    srv = HTTPServer(("127.0.0.1", 0), make_handler(broken))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_port}"
