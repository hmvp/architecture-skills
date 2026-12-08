"""The greenhouse climate service: wires the parts together and runs the cycle."""

import logging
import threading
import time
from datetime import datetime

from . import api, readings
from .alarms import AlarmMonitor
from .control import ClimateControl
from .net import DatagramListener
from .schedule import DaySchedule
from .store import StateFile

log = logging.getLogger(__name__)


class Service:
    def __init__(self, settings):
        self.settings = settings
        self.lock = threading.Lock()
        self.schedule = DaySchedule(settings.day_start, settings.night_start, settings.day_profile, settings.night_profile)
        self.control = ClimateControl(settings.zones, (settings.plc_host, settings.plc_port))
        self.alarms = AlarmMonitor(settings.zones, settings.frost_c, settings.silent_cycles * settings.cycle_s, settings.alarm_url)
        self.store = StateFile(settings.state_file)
        self.overrides = {}
        self.gateway = self.http = None
        self.cycles = 0
        self.last_cycle_at = None

    def start(self, serve_http=True):
        modes, overrides = self.store.load()
        self.control.restore(modes)
        self.overrides = {z: o for z, o in overrides.items() if z in self.control.zones}
        zones = set(self.settings.zones)
        self.gateway = DatagramListener(self.settings.gateway_port, lambda m, _: readings.accept(m, zones)).start()
        if serve_http:
            self.http = api.serve(self, self.settings.http_port)
        log.info("zones %s; readings on udp/%d; PLC at %s:%d", ", ".join(zones), self.gateway.port,
                 self.settings.plc_host, self.settings.plc_port)

    def run_cycle(self, now=None):
        now = now or datetime.now()
        scheduled = self.schedule.setpoints_at(now)
        with self.lock:
            setpoints = {zone: {**scheduled, **self.overrides.get(zone, {})} for zone in self.settings.zones}
        self.control.run_cycle(readings.snapshot(), setpoints)
        self.alarms.check()
        with self.lock:
            overrides = {z: dict(o) for z, o in self.overrides.items()}
        self.store.save_if_changed(self.control.modes, overrides)
        self.cycles += 1
        self.last_cycle_at = now

    def run_forever(self):
        next_at = time.monotonic()
        while True:
            try:
                self.run_cycle()
            except Exception:
                log.exception("cycle failed")
            next_at += self.settings.cycle_s
            time.sleep(max(0.0, next_at - time.monotonic()))

    def status(self):
        day = self.schedule.is_day(self.last_cycle_at or datetime.now())
        return {"day": day, "cycles": self.cycles, "zones": self.control.status()}

    def stop(self):
        if self.http:
            self.http.shutdown()
            self.http.server_close()
        if self.gateway:
            self.gateway.sock.close()
        self.control.sock.close()
