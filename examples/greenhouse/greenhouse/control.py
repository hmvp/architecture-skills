"""Climate control per Zone: the Climate mode, the three controllers and the commands to the PLC."""

import logging
import socket
import threading
from dataclasses import asdict, dataclass

from . import net

log = logging.getLogger(__name__)

AUTOMATIC = "automatic"
MANUAL = "manual"
MODES = (AUTOMATIC, MANUAL)


@dataclass(frozen=True)
class Commands:
    heater: bool = False
    vent: int = 0
    valve: bool = False


def below(value, limit, band, was_below):
    """True while value is under limit; once under, until it has risen band above it."""
    return value < limit or (was_below and value < limit + band)


class HeatingController:
    def __init__(self, band=1.0):
        self.band = band
        self.on = False

    def update(self, air_temp, setpoint):
        self.on = below(air_temp, setpoint - 0.5, self.band, self.on)
        return self.on


class VentilationController:
    def __init__(self, max_step=20):
        self.max_step = max_step
        self.opening = 0

    def update(self, air_temp, humidity, temp_setpoint, humidity_setpoint, heating):
        wanted = 15 * max(air_temp - (temp_setpoint + 1.0), 0) + 3 * max(humidity - humidity_setpoint, 0)
        wanted = min(100, round(wanted))
        if heating:
            wanted = min(wanted, 10)
        step = max(-self.max_step, min(self.max_step, wanted - self.opening))
        self.opening += step
        return self.opening


class IrrigationController:
    def __init__(self, dry_band=5.0, max_open_cycles=6):
        self.dry_band = dry_band
        self.max_open_cycles = max_open_cycles
        self.open_for = 0

    def update(self, soil_moisture, setpoint):
        if self.open_for:
            done = soil_moisture >= setpoint or self.open_for >= self.max_open_cycles
            self.open_for = 0 if done else self.open_for + 1
        elif soil_moisture < setpoint - self.dry_band:
            self.open_for = 1
        return self.open_for > 0


class ClimateControl:
    def __init__(self, zones, plc_addr):
        self.zones = tuple(zones)
        self.plc_addr = plc_addr
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.setblocking(False)
        self.modes = dict.fromkeys(self.zones, AUTOMATIC)
        self.manual = {zone: Commands() for zone in self.zones}
        self.commands, self.used_reading, self.actuated = (dict.fromkeys(self.zones) for _ in range(3))
        self.setpoints = {zone: {} for zone in self.zones}
        self.heating = {zone: HeatingController() for zone in self.zones}
        self.ventilation = {zone: VentilationController() for zone in self.zones}
        self.irrigation = {zone: IrrigationController() for zone in self.zones}
        self._seq = 0
        self._lock = threading.Lock()

    # Climate mode

    def restore(self, modes):
        for zone, mode in modes.items():
            if zone in self.modes and mode in MODES:
                self.modes[zone] = mode

    def set_mode(self, zone, mode):
        if zone not in self.modes:
            raise KeyError(zone)
        if mode not in MODES:
            raise ValueError(f"climate mode must be one of {', '.join(MODES)}")
        with self._lock:
            if mode == MANUAL and self.modes[zone] != MANUAL and self.commands[zone] is not None:
                self.manual[zone] = self.commands[zone]
            self.modes[zone] = mode
        log.info("zone %s: climate mode %s", zone, mode)

    def set_manual(self, zone, heater=None, vent=None, valve=None):
        if zone not in self.modes:
            raise KeyError(zone)
        with self._lock:
            if self.modes[zone] != MANUAL:
                raise PermissionError(f"zone {zone} is not in manual")
            current = self.manual[zone]
            self.manual[zone] = Commands(
                heater=current.heater if heater is None else bool(heater),
                vent=current.vent if vent is None else max(0, min(100, int(vent))),
                valve=current.valve if valve is None else bool(valve),
            )

    # The cycle

    def run_cycle(self, readings, setpoints):
        self._take_feedback()
        for zone in self.zones:
            reading, sp = readings.get(zone), setpoints[zone]
            with self._lock:
                mode, manual = self.modes[zone], self.manual[zone]
            if mode == MANUAL:
                commands = manual
            elif reading is None:
                commands = self.commands[zone]
            else:
                heater = self.heating[zone].update(reading.air_temp, sp["air_temp"])
                vent = self.ventilation[zone].update(reading.air_temp, reading.humidity, sp["air_temp"], sp["humidity"], heater)
                commands = Commands(heater, vent, self.irrigation[zone].update(reading.soil_moisture, sp["soil_moisture"]))
            self.setpoints[zone] = sp
            self.used_reading[zone] = reading
            self.commands[zone] = commands
            if commands is not None:
                self._send(zone, commands)

    def _send(self, zone, commands):
        self._seq += 1
        try:
            net.send_json(self.sock, self.plc_addr, {"zone": zone, "seq": self._seq, **asdict(commands)})
        except OSError as exc:
            log.warning("commands for %s not sent: %s", zone, exc)

    def _take_feedback(self):
        for message, _ in net.receive_pending(self.sock):
            zone = message.get("zone")
            if zone in self.actuated:
                previous = self.actuated[zone]
                self.actuated[zone] = message
                if previous and previous.get("switch") != message.get("switch"):
                    log.info("zone %s: panel switch %s", zone, message.get("switch"))

    # What the panel sees

    def status(self):
        out = {}
        for zone in self.zones:
            reading, commands, actuated = self.used_reading[zone], self.commands[zone], self.actuated[zone] or {}
            out[zone] = {
                "climate_mode": self.modes[zone],
                "setpoints": self.setpoints[zone],
                "reading": reading and asdict(reading),
                "commands": commands and asdict(commands),
                "actuated": {k: actuated[k] for k in ("heater", "vent", "valve") if k in actuated} or None,
                "panel_switch": actuated.get("switch"),
            }
        return out
