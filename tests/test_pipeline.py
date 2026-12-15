import copy

from weathercli.pipeline import WeatherPipeline


def test_process_applies_transformers_and_returns_result(
        sample_weather, transformers):
    result = WeatherPipeline(transformers).process(sample_weather)
    assert result == {
        "temperature": [32.0, 50.0, 77.0, 86.0, 59.0, 41.0, 68.0],
        "rainfall": [3.0, 7.2, 12.0, 25.5],
        "pressure": [-5, 0, 10, -12],
    }


def test_process_does_not_change_input_data(sample_weather, transformers):
    original = copy.deepcopy(sample_weather)
    WeatherPipeline(transformers).process(sample_weather)
    assert sample_weather == original


def test_len_returns_number_of_transformers(transformers):
    assert len(WeatherPipeline(transformers)) == 3


def test_iter_yields_transformers_in_order(transformers):
    pipeline = WeatherPipeline(transformers)
    names = [transformer.__name__ for transformer in pipeline]
    assert names == [
        "celsius_to_fahrenheit",
        "rainfall_filter",
        "pressure_normalizer",
    ]
