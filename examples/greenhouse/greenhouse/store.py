"""Climate modes and Setpoint overrides, kept in a JSON file across restarts."""

import json
import logging
import os

log = logging.getLogger(__name__)


class StateFile:
    def __init__(self, path):
        self.path = path
        self._saved = None

    def load(self):
        """(modes, overrides) as last saved; empty when there is no usable file."""
        try:
            with open(self.path, encoding="utf8") as f:
                data = json.load(f)
        except FileNotFoundError:
            return {}, {}
        except (OSError, ValueError) as exc:
            log.error("state file %s unreadable, starting without it: %s", self.path, exc)
            return {}, {}
        self._saved = data
        return dict(data.get("modes", {})), {z: dict(o) for z, o in data.get("overrides", {}).items()}

    def save_if_changed(self, modes, overrides):
        data = {"modes": dict(modes), "overrides": {z: dict(o) for z, o in overrides.items() if o}}
        if data == self._saved:
            return
        tmp = self.path + ".tmp"
        try:
            with open(tmp, "w", encoding="utf8") as f:
                json.dump(data, f, indent=2, sort_keys=True)
            os.replace(tmp, self.path)
        except OSError as exc:
            log.error("state file %s not written: %s", self.path, exc)
            return
        self._saved = data
