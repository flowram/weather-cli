from typing import Iterable, Iterator
import logging
from ..utils import Transformer, Weather, format_weather

logger = logging.getLogger(__name__)

class WeatherPipeline:
    """Конвейер преобразователей данных метеостанции."""

    def __init__(
        self, transformers: Iterable[Transformer]) -> None:
        """Создаёт конвейер; verbose включает вывод промежуточных шагов."""
        self._transformers = list(transformers)

    def process(self, weather: Weather) -> Weather:
        """Прогоняет данные через все преобразователи."""
        current_weather = weather
        for step_number, transformer in enumerate(self._transformers, start=1):
            current_weather = transformer(current_weather)
            logger.debug(
                f"Шаг {step_number}: {transformer.__name__}"
                f"format_weather(current_weather)"
            )
        return current_weather

    def __len__(self) -> int:
        """Возвращает количество преобразователей в конвейере."""
        return len(self._transformers)

    def __iter__(self) -> Iterator[Transformer]:
        """Итерирует по преобразователям в порядке применения."""
        return iter(self._transformers)