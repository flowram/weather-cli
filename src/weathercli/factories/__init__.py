"""Фабрики-замыкания для преобразования данных метеостанции."""

from .transforms import (
    create_celsius_to_fahrenheit,
    create_pipeline,
    create_pressure_normalizer,
    create_rainfall_filter,
)

__all__ = [
    "create_celsius_to_fahrenheit",
    "create_rainfall_filter",
    "create_pressure_normalizer",
    "create_pipeline",
]