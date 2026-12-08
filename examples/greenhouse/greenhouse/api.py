"""The HTTP JSON API the grower's panel talks to."""

import json
import re
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

# Setpoints the grower may enter.
OVERRIDE_LIMITS = {
    "air_temp": (-10.0, 45.0),
    "humidity": (0.0, 100.0),
    "soil_moisture": (0.0, 100.0),
}

ZONE_PATH = re.compile(r"^/zones/([\w-]+)/(mode|override|manual)(?:/(\w+))?$")
ACK_PATH = re.compile(r"^/alarms/(\d+)/ack$")


class ApiHandler(BaseHTTPRequestHandler):
    server_version = "greenhouse/1"

    def _reply(self, status, body):
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _body(self):
        try:
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
        except ValueError:
            return None
        return body if isinstance(body, dict) else None

    def do_GET(self):
        if self.path == "/state":
            self._reply(200, self.server.service.status())
        else:
            self._reply(404, {"error": "not found"})

    def do_PUT(self):
        m, body = ZONE_PATH.match(self.path), self._body()
        if not m or m.group(3):
            return self._reply(404, {"error": "not found"})
        if body is None:
            return self._reply(400, {"error": "body must be a JSON object"})
        zone, what, control = m.group(1), m.group(2), self.server.service.control
        try:
            if what == "mode":
                control.set_mode(zone, body.get("mode"))
                self._reply(200, {"zone": zone, "climate_mode": body.get("mode")})
            elif what == "manual":
                control.set_manual(zone, body.get("heater"), body.get("vent"), body.get("valve"))
                self._reply(200, {"zone": zone, "manual": body})
            else:
                self._put_override(zone, body)
        except KeyError:
            self._reply(404, {"error": f"unknown zone {zone}"})
        except ValueError as exc:
            self._reply(400, {"error": str(exc)})
        except PermissionError as exc:
            self._reply(409, {"error": str(exc)})

    def _put_override(self, zone, body):
        service = self.server.service
        if zone not in service.control.zones:
            raise KeyError(zone)
        accepted = {}
        for quantity, value in body.items():
            if quantity not in OVERRIDE_LIMITS:
                return self._reply(400, {"error": f"no setpoint {quantity}"})
            try:
                value = float(value)
            except (TypeError, ValueError):
                return self._reply(400, {"error": f"{quantity} must be a number"})
            low, high = OVERRIDE_LIMITS[quantity]
            if not low <= value <= high:
                return self._reply(422, {"error": f"{quantity} {value} outside {low}..{high}"})
            accepted[quantity] = value
        with service.lock:
            service.overrides.setdefault(zone, {}).update(accepted)
            current = dict(service.overrides[zone])
        self._reply(200, {"zone": zone, "override": current})

    def do_DELETE(self):
        m = ZONE_PATH.match(self.path)
        if not m or m.group(2) != "override":
            return self._reply(404, {"error": "not found"})
        service, zone, quantity = self.server.service, m.group(1), m.group(3)
        with service.lock:
            current = service.overrides.get(zone, {})
            if quantity:
                current.pop(quantity, None)
            else:
                current.clear()
        self._reply(200, {"zone": zone, "override": dict(current)})

    def do_POST(self):
        m = ACK_PATH.match(self.path)
        if not m:
            return self._reply(404, {"error": "not found"})
        if self.server.service.alarms.find(int(m.group(1))) is None:
            return self._reply(404, {"error": "no such active alarm"})
        self._reply(501, {"error": "acknowledging alarms is not supported yet"})


def serve(service, port):
    server = ThreadingHTTPServer(("0.0.0.0", port), ApiHandler)
    server.daemon_threads = True
    server.service = service
    threading.Thread(target=server.serve_forever, name="http", daemon=True).start()
    return server
