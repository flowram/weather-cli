import copy

import pytest

from weathercli.factories import (
    create_celsius_to_fahrenheit,
    create_pipeline,
    create_pressure_normalizer,
    create_rainfall_filter,
)


def test_celsius_to_fahrenheit_converts_all_temperatures(sample_weather):
    result = create_celsius_to_fahrenheit()(sample_weather)
    assert result["temperature"] == [32.0, 50.0, 77.0, 86.0, 59.0, 41.0, 68.0]


@pytest.mark.parametrize("celsius, fahrenheit", [
    (0, 32.0),
    (100, 212.0),
    (-40, -40.0),
    (37, 98.6),
])
def test_celsius_to_fahrenheit_known_points(celsius, fahrenheit):
    result = create_celsius_to_fahrenheit()({"temperature": [celsius]})
    assert result["temperature"] == [pytest.approx(fahrenheit)]


def test_rainfall_filter_keeps_values_not_below_threshold(sample_weather):
    result = create_rainfall_filter(3.0)(sample_weather)
    assert result["rainfall"] == [3.0, 7.2, 12.0, 25.5]


@pytest.mark.parametrize("min_mm, expected_count", [
    (0.0, 6),
    (3.0, 4),
    (12.0, 2),
    (100.0, 0),
])
def test_rainfall_filter_count_depends_on_threshold(
        sample_weather, min_mm, expected_count):
    result = create_rainfall_filter(min_mm)(sample_weather)
    assert len(result["rainfall"]) == expected_count


def test_rainfall_filter_keeps_value_equal_to_threshold():
    result = create_rainfall_filter(2.5)({"rainfall": [2.0, 2.5, 3.0]})
    assert result["rainfall"] == [2.5, 3.0]


def test_pressure_normalizer_subtracts_reference(sample_weather):
    result = create_pressure_normalizer(760)(sample_weather)
    assert result["pressure"] == [-5, 0, 10, -12]


def test_filters_with_different_thresholds_work_independently(sample_weather):
    low = create_rainfall_filter(3.0)
    high = create_rainfall_filter(10.0)
    assert high(sample_weather)["rainfall"] == [12.0, 25.5]
    assert low(sample_weather)["rainfall"] == [3.0, 7.2, 12.0, 25.5]
    assert high(sample_weather)["rainfall"] == [12.0, 25.5]


def test_factories_do_not_change_input_data(sample_weather, transformers):
    original = copy.deepcopy(sample_weather)
    for transformer in transformers:
        transformer(sample_weather)
    assert sample_weather == original


def test_create_pipeline_applies_all_transformers(
        sample_weather, transformers):
    result = create_pipeline(transformers)(sample_weather)
    assert result == {
        "temperature": [32.0, 50.0, 77.0, 86.0, 59.0, 41.0, 68.0],
        "rainfall": [3.0, 7.2, 12.0, 25.5],
        "pressure": [-5, 0, 10, -12],
    }


def test_create_pipeline_applies_transformers_in_given_order():
    def add_one(weather):
        return {"x": [value + 1 for value in weather["x"]]}

    def double(weather):
        return {"x": [value * 2 for value in weather["x"]]}

    assert create_pipeline([add_one, double])({"x": [1]}) == {"x": [4]}
    assert create_pipeline([double, add_one])({"x": [1]}) == {"x": [3]}
