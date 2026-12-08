import json
import os
import tempfile
import unittest
import urllib.error
import urllib.request

from greenhouse import readings, simulate
from greenhouse.service import Service
from greenhouse.settings import Settings, from_env


class ApiTest(unittest.TestCase):
    def setUp(self):
        readings.clear()
        state_dir = tempfile.mkdtemp()
        self.state_file = os.path.join(state_dir, "state.json")
        settings = Settings(zones=("north",), gateway_port=0, http_port=0, plc_port=9, state_file=self.state_file)
        self.service = Service(settings)
        self.service.start()
        self.addCleanup(self.service.stop)
        self.base = f"http://127.0.0.1:{self.service.http.server_address[1]}"

    def request(self, method, path, body=None):
        data = None if body is None else json.dumps(body).encode()
        req = urllib.request.Request(self.base + path, data=data, method=method)
        try:
            with urllib.request.urlopen(req, timeout=5) as resp:
                return resp.status, json.load(resp)
        except urllib.error.HTTPError as err:
            with err:
                return err.code, json.load(err)

    def test_an_override_within_the_limits_is_used_and_saved(self):
        self.assertEqual(self.request("PUT", "/zones/north/override", {"air_temp": 25})[0], 200)
        self.service.run_cycle()
        self.assertEqual(self.request("GET", "/state")[1]["zones"]["north"]["setpoints"]["air_temp"], 25.0)
        with open(self.state_file, encoding="utf8") as f:
            self.assertEqual(json.load(f)["overrides"], {"north": {"air_temp": 25.0}})

    def test_an_override_outside_the_limits_is_refused(self):
        status, _ = self.request("PUT", "/zones/north/override", {"air_temp": 48})
        self.assertEqual(status, 422)
        self.assertEqual(self.service.overrides, {})

    def test_the_climate_mode_is_restored_after_a_restart(self):
        self.assertEqual(self.request("PUT", "/zones/north/mode", {"mode": "manual"})[0], 200)
        self.service.run_cycle()
        again = Service(self.service.settings)
        self.addCleanup(again.control.sock.close)
        again.control.restore(again.store.load()[0])
        self.assertEqual(again.control.modes, {"north": "manual"})

    def test_an_unknown_climate_mode_is_refused(self):
        self.assertEqual(self.request("PUT", "/zones/north/mode", {"mode": "eco"})[0], 400)


class SettingsTest(unittest.TestCase):
    def test_profiles_and_zones_from_the_environment(self):
        settings = from_env({"GREENHOUSE_ZONES": "a, b", "GREENHOUSE_DAY_PROFILE": "air_temp=21,humidity=65"})
        self.assertEqual(settings.zones, ("a", "b"))
        self.assertEqual(settings.day_profile, {"air_temp": 21.0, "humidity": 65.0})


class SimulationTest(unittest.TestCase):
    def test_commands_reach_the_plant_and_come_back_as_actuated_values(self):
        status = simulate.run(Settings(zones=("north", "south")), cycles=5)
        for zone in ("north", "south"):
            self.assertIsNotNone(status["zones"][zone]["commands"])
            self.assertEqual(status["zones"][zone]["panel_switch"], "remote")


if __name__ == "__main__":
    unittest.main()
