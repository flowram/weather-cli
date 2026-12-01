import unittest

from weathercli.analyzers import WeatherReport
from weathercli.factories import (create_celsius_to_fahrenheit, create_rainfall_filter)


class TestWeatherReport(unittest.TestCase):
    def setUp(self):
        self.weather = {"temperature": [0, 10], "rainfall": [1.0, 5.0, 9.0]}

    def test_len_counts_all_values(self):
        self.assertEqual(len(WeatherReport(self.weather)), 5)

    def test_call_applies_transformer_and_records_history(self):
        report = WeatherReport(self.weather)
        report(create_celsius_to_fahrenheit())
        report(create_rainfall_filter(5.0))
        self.assertEqual(
            report.history(), ["celsius_to_fahrenheit", "rainfall_filter"]
        )
        self.assertEqual(len(report), 4)

    def test_str_contains_data(self):
        text = str(WeatherReport(self.weather))
        self.assertIn("Отчёт о погоде:", text)
        self.assertIn("temperature", text)

    def test_original_data_is_not_changed(self):
        report = WeatherReport(self.weather)
        report(create_rainfall_filter(5.0))
        self.assertEqual(self.weather["rainfall"], [1.0, 5.0, 9.0])


if __name__ == "__main__":
    unittest.main()
