"""Run the service against an in-process plant model, for tests and demos.

The plant stands in for the sensor gateway and the PLC: it sends readings to the
service's gateway port and answers its commands, over UDP on the loopback.
"""

import dataclasses
import os
import socket
import tempfile
import time
from datetime import datetime, timedelta

from . import net, readings
from .service import Service

LOOPBACK = "127.0.0.1"


class Plant:
    def __init__(self, zones, outside_c=8.0):
        self.outside_c = outside_c
        self.climate = {z: {"air_temp": 14.0 + n, "humidity": 75.0, "soil_moisture": 33.0 + 2 * n} for n, z in enumerate(zones)}
        self.actuators = {z: {"heater": False, "vent": 0, "valve": False} for z in zones}
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.bind((LOOPBACK, 0))
        self.sock.setblocking(False)
        self.gateway = None

    def step(self, dt_s):
        k = dt_s / 10.0
        for zone, c in self.climate.items():
            a = self.actuators[zone]
            vent, outside = a["vent"] / 100.0, self.outside_c
            c["air_temp"] += k * (0.02 * (outside - c["air_temp"]) + 0.6 * a["heater"] - 0.05 * vent * (c["air_temp"] - outside))
            c["humidity"] = min(100.0, max(0.0, c["humidity"] + k * (0.01 * (60.0 - c["humidity"]) + 0.5 * a["valve"] - 2.0 * vent)))
            c["soil_moisture"] = min(100.0, max(0.0, c["soil_moisture"] + k * (1.5 * a["valve"] - 0.15)))
            net.send_json(self.sock, self.gateway, {"zone": zone, **{q: round(v, 2) for q, v in c.items()}})

    def answer_commands(self):
        for message, addr in net.receive_pending(self.sock):
            zone = message.get("zone")
            if zone in self.actuators:
                self.actuators[zone] = {k: message[k] for k in ("heater", "vent", "valve")}
                net.send_json(self.sock, addr, {"zone": zone, **self.actuators[zone], "switch": "remote"})


def run(settings, cycles=60, start=None, serve_http=False):
    """Run `cycles` cycles of simulated time as fast as the plant answers; return the last status."""
    plant = Plant(settings.zones)
    settings = dataclasses.replace(
        settings, plc_host=LOOPBACK, plc_port=plant.sock.getsockname()[1], gateway_port=0,
        http_port=0 if serve_http else settings.http_port,
        state_file=os.path.join(tempfile.mkdtemp(prefix="greenhouse-sim-"), "state.json"),
    )
    readings.clear()
    service = Service(settings)
    service.start(serve_http=serve_http)
    plant.gateway = (LOOPBACK, service.gateway.port)
    now = start or datetime.now().replace(hour=5, minute=50, second=0, microsecond=0)
    try:
        for _ in range(cycles):
            before = dict(readings.last_seen)
            plant.step(settings.cycle_s)
            deadline = time.monotonic() + 1.0
            while any(readings.last_seen.get(z) == before.get(z) for z in settings.zones) and time.monotonic() < deadline:
                time.sleep(0.002)
            service.run_cycle(now)
            time.sleep(0.005)
            plant.answer_commands()
            now += timedelta(seconds=settings.cycle_s)
        return {**service.status(), "plant": plant.climate}
    finally:
        service.stop()
        plant.sock.close()
