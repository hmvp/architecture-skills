"""A JSON description of the service's interface, for the teams that build against it."""

from dataclasses import fields

from . import __version__
from .alarms import Alarm
from .api import OVERRIDE_LIMITS
from .control import MODES, Commands
from .readings import PLAUSIBLE, Reading

TYPES = {bool: "boolean", int: "integer", float: "number", str: "string"}


def _fields(cls, skip=()):
    return {f.name: TYPES.get(f.type, str(f.type)) for f in fields(cls) if f.name not in skip}


def describe():
    commands = _fields(Commands)
    return {
        "service": "greenhouse",
        "version": __version__,
        "messages": {
            "reading": {"from": "sensor gateway, udp json on GREENHOUSE_GATEWAY_PORT",
                        "fields": _fields(Reading, skip=("at",)), "plausible": PLAUSIBLE},
            "command": {"to": "plc, udp json to GREENHOUSE_PLC_HOST:GREENHOUSE_PLC_PORT",
                        "fields": {"zone": "string", "seq": "integer", **commands}},
            "feedback": {"from": "plc, in reply to a command", "fields": {"zone": "string", **commands, "switch": "remote|local"}},
            "alarm": {"to": "GREENHOUSE_ALARM_URL, http post", "fields": {"event": "raised|cleared", **_fields(Alarm)}},
        },
        "endpoints": {
            "GET /state": {"returns": "per zone: climate_mode, setpoints, reading, commands, actuated, panel_switch"},
            "PUT /zones/{zone}/mode": {"body": {"mode": "|".join(MODES)}},
            "PUT /zones/{zone}/override": {"body": {q: "number" for q in OVERRIDE_LIMITS}, "limits": OVERRIDE_LIMITS},
            "DELETE /zones/{zone}/override[/{quantity}]": {},
            "PUT /zones/{zone}/manual": {"body": commands, "only in": "manual"},
            "POST /alarms/{id}/ack": {"status": "not supported yet, answers 501"},
        },
    }
