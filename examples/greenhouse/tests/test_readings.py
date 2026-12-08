import unittest

from greenhouse import readings

ZONES = {"north"}


class ReadingsTest(unittest.TestCase):
    def setUp(self):
        readings.clear()

    def test_a_plausible_reading_becomes_the_latest(self):
        readings.accept({"zone": "north", "air_temp": 18.5, "humidity": 71, "soil_moisture": 38}, ZONES)
        self.assertEqual(readings.snapshot()["north"].air_temp, 18.5)

    def test_an_implausible_reading_is_dropped(self):
        readings.accept({"zone": "north", "air_temp": 85.0, "humidity": 71, "soil_moisture": 38}, ZONES)
        self.assertEqual(readings.snapshot(), {})

    def test_an_unknown_zone_is_dropped(self):
        self.assertIsNone(readings.validate({"zone": "east", "air_temp": 18, "humidity": 70, "soil_moisture": 40}, ZONES))


if __name__ == "__main__":
    unittest.main()
