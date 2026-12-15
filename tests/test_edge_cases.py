"""Граничные случаи и обработка исключений."""

import pytest

from weathercli.analyzers import WeatherReport
from weathercli.factories import (
    create_celsius_to_fahrenheit,
    create_pressure_normalizer,
    create_rainfall_filter,
)
from weathercli.pipeline import WeatherPipeline

TRANSFORMERS_BY_KEY = [
    pytest.param(create_celsius_to_fahrenheit(), "temperature",
                 id="celsius_to_fahrenheit"),
    pytest.param(create_rainfall_filter(1.0), "rainfall",
                 id="rainfall_filter"),
    pytest.param(create_pressure_normalizer(760), "pressure",
                 id="pressure_normalizer"),
]


# ---------- пустые данные ----------

@pytest.mark.parametrize("transformer, key", TRANSFORMERS_BY_KEY)
def test_transformer_returns_empty_list_for_empty_input(transformer, key):
    assert transformer({key: []}) == {key: []}


def test_pipeline_returns_empty_data_for_empty_weather(transformers):
    assert WeatherPipeline(transformers).process({}) == {}


def test_report_of_empty_data_has_zero_length_and_readable_text():
    report = WeatherReport({})
    assert len(report) == 0
    assert str(report) == "Отчёт о погоде:"


# ---------- отсутствующий ключ ----------

@pytest.mark.parametrize("transformer, key", TRANSFORMERS_BY_KEY)
def test_transformer_returns_data_unchanged_when_key_is_missing(
        transformer, key):
    data = {"other": [1, 2]}
    assert transformer(data) == {"other": [1, 2]}


# ---------- один элемент ----------

@pytest.mark.parametrize("transformer, key, values, expected", [
    pytest.param(create_celsius_to_fahrenheit(), "temperature",
                 [100], [212.0], id="celsius_to_fahrenheit"),
    pytest.param(create_rainfall_filter(3.0), "rainfall",
                 [5.0], [5.0], id="rainfall_filter"),
    pytest.param(create_pressure_normalizer(760), "pressure",
                 [761], [1], id="pressure_normalizer"),
])
def test_transformer_works_with_single_value(
        transformer, key, values, expected):
    assert transformer({key: values})[key] == expected


# ---------- все проходят / никто не проходит фильтр ----------

def test_rainfall_filter_keeps_every_value_when_all_pass():
    values = [1.0, 2.0, 3.0]
    result = create_rainfall_filter(0.5)({"rainfall": values})
    assert result["rainfall"] == values


def test_rainfall_filter_returns_empty_list_when_none_pass():
    result = create_rainfall_filter(100.0)({"rainfall": [1.0, 2.0, 3.0]})
    assert result["rainfall"] == []


# ---------- исключения ----------

def test_celsius_to_fahrenheit_raises_type_error_for_invalid_values():
    with pytest.raises(TypeError):
        create_celsius_to_fahrenheit()({"temperature": "aguh"})


def test_pipeline_raises_type_error_for_non_callable_transformer():
    with pytest.raises(TypeError):
        WeatherPipeline([42]).process({"temperature": [1]})
