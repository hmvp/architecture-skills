import unittest
from datetime import datetime

from greenhouse import readings
from greenhouse.control import MANUAL, ClimateControl, HeatingController, IrrigationController
from greenhouse.schedule import DaySchedule

SETPOINTS = {"air_temp": 20.0, "humidity": 70.0, "soil_moisture": 40.0}


def reading(zone="north", air_temp=20.0, humidity=70.0, soil_moisture=40.0):
    return readings.Reading(zone, air_temp, humidity, soil_moisture, at=0.0)


class HeatingTest(unittest.TestCase):
    def test_switches_on_below_and_off_above_the_band(self):
        heating = HeatingController(band=1.0)
        self.assertTrue(heating.update(19.0, 20.0))
        self.assertTrue(heating.update(20.0, 20.0))
        self.assertFalse(heating.update(20.6, 20.0))


class IrrigationTest(unittest.TestCase):
    def test_closes_after_the_longest_watering(self):
        irrigation = IrrigationController(dry_band=5.0, max_open_cycles=2)
        self.assertEqual([irrigation.update(30.0, 40.0) for _ in range(4)], [True, True, False, True])


class ClimateControlTest(unittest.TestCase):
    def setUp(self):
        self.control = ClimateControl(["north"], ("127.0.0.1", 9))
        self.addCleanup(self.control.sock.close)

    def test_manual_commands_go_out_as_given(self):
        self.control.set_mode("north", MANUAL)
        self.control.set_manual("north", heater=True, vent=150)
        self.control.run_cycle({"north": reading(air_temp=30.0)}, {"north": SETPOINTS})
        commands = self.control.commands["north"]
        self.assertTrue(commands.heater)
        self.assertEqual(commands.vent, 100)

    def test_manual_commands_are_refused_in_automatic(self):
        with self.assertRaises(PermissionError):
            self.control.set_manual("north", heater=True)

    def test_no_commands_before_the_first_reading(self):
        self.control.run_cycle({}, {"north": SETPOINTS})
        self.assertIsNone(self.control.commands["north"])


class DayScheduleTest(unittest.TestCase):
    def test_night_profile_after_night_start(self):
        schedule = DaySchedule("06:00", "20:00", {"air_temp": 22.0}, {"air_temp": 17.0})
        self.assertEqual(schedule.setpoints_at(datetime(2026, 12, 1, 12, 0))["air_temp"], 22.0)
        self.assertEqual(schedule.setpoints_at(datetime(2026, 12, 1, 21, 0))["air_temp"], 17.0)


if __name__ == "__main__":
    unittest.main()
