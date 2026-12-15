import pytest

from weathercli.analyzers import WeatherReport
from weathercli.factories import (
    create_celsius_to_fahrenheit,
    create_rainfall_filter,
)


@pytest.fixture
def report(sample_weather):
    """Отчёт на свежих тестовых данных."""
    return WeatherReport(sample_weather)


def test_len_returns_total_number_of_values(report):
    assert len(report) == 17


def test_call_applies_transformer_to_data(report):
    report(create_rainfall_filter(3.0))
    assert len(report) == 15


def test_call_adds_transformer_name_to_history(report):
    report(create_celsius_to_fahrenheit())
    assert report.history() == ["celsius_to_fahrenheit"]


def test_history_of_new_report_is_empty(report):
    assert report.history() == []


def test_history_keeps_transformers_in_order_of_application(report):
    report(create_rainfall_filter(3.0))
    report(create_celsius_to_fahrenheit())
    assert report.history() == ["rainfall_filter", "celsius_to_fahrenheit"]


def test_str_shows_readable_report_instead_of_memory_address(report):
    text = str(report)
    assert text.startswith("Отчёт о погоде")
    assert "temperature" in text
    assert "object at" not in text


def test_report_does_not_change_original_data(sample_weather):
    report = WeatherReport(sample_weather)
    report(create_rainfall_filter(3.0))
    assert len(sample_weather["rainfall"]) == 6