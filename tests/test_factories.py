import unittest

from weathercli.factories import (  # noqa: E402
    create_celsius_to_fahrenheit,
    create_pipeline,
    create_pressure_normalizer,
    create_rainfall_filter,
)


class TestFactories(unittest.TestCase):
    def test_celsius_to_fahrenheit(self):
        result = create_celsius_to_fahrenheit()({"temperature": [0, 100]})
        self.assertEqual(result["temperature"], [32.0, 212.0])

    def test_rainfall_filter_keeps_boundary(self):
        result = create_rainfall_filter(3.0)({"rainfall": [1.5, 3.0, 7.2]})
        self.assertEqual(result["rainfall"], [3.0, 7.2])

    def test_pressure_normalizer(self):
        result = create_pressure_normalizer(760)({"pressure": [755, 760, 770]})
        self.assertEqual(result["pressure"], [-5, 0, 10])

    def test_missing_key_returns_data_unchanged(self):
        weather = {"pressure": [750]}
        self.assertEqual(create_rainfall_filter(1.0)(weather), weather)

    def test_empty_input(self):
        result = create_rainfall_filter(1.0)({"rainfall": []})
        self.assertEqual(result, {"rainfall": []})

    def test_input_is_not_mutated(self):
        weather = {"temperature": [0]}
        create_celsius_to_fahrenheit()(weather)
        self.assertEqual(weather, {"temperature": [0]})

    def test_create_pipeline_applies_in_order(self):
        pipeline = create_pipeline([
            create_celsius_to_fahrenheit(),
            create_rainfall_filter(3.0),
        ])
        result = pipeline({"temperature": [0], "rainfall": [1.0, 5.0]})
        self.assertEqual(result, {"temperature": [32.0], "rainfall": [5.0]})


if __name__ == "__main__":
    unittest.main()
