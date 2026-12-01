"""Общие типы и функции форматирования для пакета weathercli."""

from typing import Any, Callable, Dict, List

Weather = Dict[str, List[float]]
Transformer = Callable[[Weather], Weather]


def format_value(value: Any, max_items: int = 5) -> str:
    """Компактно форматирует значение для вывода и логов."""
    if isinstance(value, dict):
        inner = ", ".join(
            f"{key}: {format_value(item, max_items)}"
            for key, item in value.items()
        )
        return "{" + inner + "}"
    if isinstance(value, (list, tuple)):
        shown = ", ".join(format_value(item) for item in value[:max_items])
        if len(value) > max_items:
            shown += f", ... (всего {len(value)})"
        return f"[{shown}]"
    if isinstance(value, float):
        return f"{value:.1f}"
    if isinstance(value, str):
        return repr(value)
    return str(value)


def format_weather(weather: Weather) -> str:
    """Форматирует данные метеостанции: одна строка на каждый показатель."""
    lines = []
    for key, values in weather.items():
        lines.append(f"  {key}: {format_value(values)}")
    return "\n".join(lines)
