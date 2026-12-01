import unittest

from weathercli.pipeline import WeatherPipeline
from weathercli.factories import (
    create_celsius_to_fahrenheit,
    create_pressure_normalizer,
    create_rainfall_filter,
)


class TestWeatherPipeline(unittest.TestCase):
    def setUp(self):
        self.transformers = [
            create_celsius_to_fahrenheit(),
            create_rainfall_filter(3.0),
            create_pressure_normalizer(760),
        ]
        self.weather = {
            "temperature": [0, 100],
            "rainfall": [1.0, 5.0],
            "pressure": [755, 770],
        }

    def test_process_result(self):
        pipeline = WeatherPipeline(self.transformers)
        result = pipeline.process(self.weather)
        self.assertEqual(result, {
            "temperature": [32.0, 212.0],
            "rainfall": [5.0],
            "pressure": [-5, 10],
        })

    def test_len_and_iter(self):
        pipeline = WeatherPipeline(self.transformers)
        self.assertEqual(len(pipeline), 3)
        names = [t.__name__ for t in pipeline]
        self.assertEqual(names, [
            "celsius_to_fahrenheit",
            "rainfall_filter",
            "pressure_normalizer",
        ])

    def test_empty_pipeline_returns_data_unchanged(self):
        pipeline = WeatherPipeline([])
        self.assertEqual(pipeline.process(self.weather), self.weather)


if __name__ == "__main__":
    unittest.main()
