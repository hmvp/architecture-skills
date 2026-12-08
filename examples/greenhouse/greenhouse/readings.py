"""Climate readings from the sensor gateway: validation and the latest reading per Zone."""

import logging
import threading
import time
from dataclasses import dataclass

log = logging.getLogger(__name__)

QUANTITIES = ("air_temp", "humidity", "soil_moisture")

# What the sensors can plausibly report; anything outside is a sensor or wiring fault.
PLAUSIBLE = {
    "air_temp": (-10.0, 50.0),
    "humidity": (0.0, 100.0),
    "soil_moisture": (0.0, 100.0),
}


@dataclass(frozen=True)
class Reading:
    zone: str
    air_temp: float
    humidity: float
    soil_moisture: float
    at: float


latest = {}
last_seen = {}
_lock = threading.Lock()


def validate(message, zones):
    """A Reading from a gateway message, or None when the message cannot be trusted."""
    zone = message.get("zone")
    if zone not in zones:
        log.warning("reading for unknown zone %r dropped", zone)
        return None
    values = {}
    for quantity in QUANTITIES:
        try:
            value = float(message[quantity])
        except (KeyError, TypeError, ValueError):
            log.warning("reading for %s without a usable %s dropped", zone, quantity)
            return None
        low, high = PLAUSIBLE[quantity]
        if not low <= value <= high:
            log.warning("reading for %s dropped: %s %.1f outside %.1f..%.1f", zone, quantity, value, low, high)
            return None
        values[quantity] = value
    return Reading(zone=zone, at=time.time(), **values)


def accept(message, zones):
    reading = validate(message, zones)
    if reading is None:
        return
    with _lock:
        latest[reading.zone] = reading
        last_seen[reading.zone] = time.monotonic()


def snapshot():
    with _lock:
        return dict(latest)


def clear():
    with _lock:
        latest.clear()
        last_seen.clear()
