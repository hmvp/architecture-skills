"""Alarms: frost and sensor silent, per Zone, pushed to the grower's panel."""

import itertools
import json
import logging
import time
import urllib.request
from dataclasses import asdict, dataclass

from . import readings
from .control import below

log = logging.getLogger(__name__)

FROST = "frost"
SENSOR_SILENT = "sensor_silent"


@dataclass
class Alarm:
    id: int
    zone: str
    kind: str
    message: str
    raised_at: float
    acknowledged: bool = False


class AlarmMonitor:
    def __init__(self, zones, frost_c, silent_after_s, notify_url=""):
        self.zones = tuple(zones)
        self.frost_c = frost_c
        self.silent_after_s = silent_after_s
        self.notify_url = notify_url
        self.started = time.monotonic()
        self.active = {}
        self._frosty = {zone: False for zone in self.zones}
        self._ids = itertools.count(1)

    def check(self):
        now = time.monotonic()
        for zone in self.zones:
            seen = readings.last_seen.get(zone, self.started)
            self._set(zone, SENSOR_SILENT, now - seen > self.silent_after_s,
                      f"no reading from zone {zone} for {now - seen:.0f} s")
            reading = readings.latest.get(zone)
            if reading is not None:
                self._frosty[zone] = below(reading.air_temp, self.frost_c, 1.0, self._frosty[zone])
                self._set(zone, FROST, self._frosty[zone],
                          f"zone {zone} at {reading.air_temp:.1f} °C, frost below {self.frost_c:.1f} °C")

    def _set(self, zone, kind, on, message):
        key = (zone, kind)
        if on and key not in self.active:
            alarm = Alarm(next(self._ids), zone, kind, message, time.time())
            self.active[key] = alarm
            log.warning("alarm %d: %s", alarm.id, message)
            self._notify("raised", alarm)
        elif not on and key in self.active:
            alarm = self.active.pop(key)
            log.info("alarm %d cleared", alarm.id)
            self._notify("cleared", alarm)

    def _notify(self, event, alarm):
        if not self.notify_url:
            return
        body = json.dumps({"event": event, **asdict(alarm)}).encode()
        request = urllib.request.Request(self.notify_url, data=body, headers={"Content-Type": "application/json"})
        try:
            urllib.request.urlopen(request, timeout=3).close()
        except OSError as exc:
            log.warning("alarm %d not delivered: %s", alarm.id, exc)

    def find(self, alarm_id):
        return next((a for a in self.active.values() if a.id == alarm_id), None)
