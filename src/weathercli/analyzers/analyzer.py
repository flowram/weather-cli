from typing import List

from ..utils import Transformer, Weather, format_value


class WeatherReport:
    """Отчёт о погоде с историей применённых преобразователей."""

    def __init__(self, weather: Weather) -> None:
        """Создаёт отчёт на основе копии переданных данных."""
        self._data = dict(weather)
        self._history: List[str] = []

    def __call__(self, transformer: Transformer) -> None:
        """Применяет преобразователь к данным и запоминает его имя."""
        self._data = transformer(self._data)
        self._history.append(transformer.__name__)

    def __len__(self) -> int:
        """Возвращает общее количество значений по всем показателям."""
        total = 0
        for values in self._data.values():
            total += len(values)
        return total

    def __str__(self) -> str:
        """Возвращает текстовое представление отчёта."""
        lines = ["Отчёт о погоде:"]
        for key, values in self._data.items():
            lines.append(f"  {key}: {format_value(values)}")
        return "\n".join(lines)

    def history(self) -> List[str]:
        """Возвращает список имён применённых преобразователей."""
        return self._history

    @property
    def data(self) -> Weather:
        """Текущие данные отчёта (копия словаря, для режима stats в CLI)."""
        return dict(self._data)
