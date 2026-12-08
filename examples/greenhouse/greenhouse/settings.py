"""Settings, read once from the environment at start: GREENHOUSE_<FIELD> for each field."""

import dataclasses
import os
from dataclasses import dataclass, field


def _profile(text):
    """Parse "air_temp=22,humidity=70" into {"air_temp": 22.0, "humidity": 70.0}."""
    pairs = (part.partition("=") for part in text.split(",") if part.strip())
    return {key.strip(): float(value) for key, _, value in pairs}


def _zones(text):
    return tuple(z.strip() for z in text.split(",") if z.strip())


@dataclass(frozen=True)
class Settings:
    zones: tuple = ("north", "south", "propagation")
    cycle_s: float = 10.0
    gateway_port: int = 5005
    plc_host: str = "127.0.0.1"
    plc_port: int = 5006
    http_port: int = 8080
    state_file: str = "greenhouse-state.json"
    alarm_url: str = ""
    day_start: str = "06:00"
    night_start: str = "20:00"
    day_profile: dict = field(default_factory=lambda: {"air_temp": 22.0, "humidity": 70.0, "soil_moisture": 40.0})
    night_profile: dict = field(default_factory=lambda: {"air_temp": 17.0, "humidity": 80.0, "soil_moisture": 40.0})
    silent_cycles: int = 3
    frost_c: float = 2.0


CASTS = {tuple: _zones, dict: _profile}


def from_env(env=None):
    env = os.environ if env is None else env
    values = {}
    for f in dataclasses.fields(Settings):
        text = env.get("GREENHOUSE_" + f.name.upper())
        if text:
            values[f.name] = CASTS.get(f.type, f.type)(text)
    return Settings(**values)
