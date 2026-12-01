from typing import Iterable

from ..utils import Transformer, Weather


def create_celsius_to_fahrenheit() -> Transformer:
    """Возвращает преобразователь температуры: Цельсий -> Фаренгейт."""
    def celsius_to_fahrenheit(weather) -> Weather:
        if "temperature" not in weather:
            return weather
        fahrenheit_values = []
        for c in weather["temperature"]:
            fahrenheit_values.append(c * 9 / 5 + 32)
        new_weather = dict(weather)
        new_weather["temperature"] = fahrenheit_values
        return new_weather
    return celsius_to_fahrenheit


def create_rainfall_filter(min_mm) -> Transformer:
    """Возвращает фильтр, оставляющий осадки не меньше min_mm миллиметров."""
    def rainfall_filter(weather) -> Weather:
        if "rainfall" not in weather:
            return weather
        filtered_rainfall = []
        for rainfall_mm in weather["rainfall"]:
            if rainfall_mm >= min_mm:
                filtered_rainfall.append(rainfall_mm)
        new_weather = dict(weather)
        new_weather["rainfall"] = filtered_rainfall
        return new_weather
    return rainfall_filter


def create_pressure_normalizer(reference)-> Transformer:
    """Возвращает преобразователь давления: отклонение от эталона reference."""
    def pressure_normalizer(weather) -> Weather:
        if "pressure" not in weather:
            return weather
        normalized_pressure = []
        for pressure_value in weather["pressure"]:
            normalized_pressure.append(pressure_value - reference)
        new_weather = dict(weather)
        new_weather["pressure"] = normalized_pressure
        return new_weather
    return pressure_normalizer


def create_pipeline(transformers)-> Transformer:
    """Возвращает функцию, последовательно применяющую все преобразователи."""
    def pipeline(weather) -> Weather:
        current_weather = weather
        for transformer in transformers:
            current_weather = transformer(current_weather)
        return current_weather
    return pipeline

