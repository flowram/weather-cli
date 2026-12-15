import pytest

from weathercli.factories import (
    create_celsius_to_fahrenheit,
    create_pressure_normalizer,
    create_rainfall_filter,
)


@pytest.fixture
def sample_weather():
    return {
        "temperature": [0, 10, 25, 30, 15, 5, 20],
        "rainfall": [0.0, 1.5, 3.0, 7.2, 12.0, 25.5],
        "pressure": [755, 760, 770, 748],
    }


@pytest.fixture
def transformers():
    """Три преобразователя: Фаренгейты, фильтр осадков, давление."""
    return [
        create_celsius_to_fahrenheit(),
        create_rainfall_filter(3.0),
        create_pressure_normalizer(760),
    ]
