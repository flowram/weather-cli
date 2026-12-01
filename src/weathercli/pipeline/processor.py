from typing import Iterable, Iterator

from ..utils import Transformer, Weather, format_weather


class WeatherPipeline:
    """Конвейер преобразователей данных метеостанции."""

    def __init__(
        self, transformers: Iterable[Transformer], verbose: bool = True
    ) -> None:
        """Создаёт конвейер; verbose включает вывод промежуточных шагов."""
        self._transformers = list(transformers)
        self._verbose = verbose

    def process(self, weather: Weather) -> Weather:
        """Прогоняет данные через все преобразователи."""
        current_weather = weather
        for step_number, transformer in enumerate(self._transformers, start=1):
            current_weather = transformer(current_weather)
            if self._verbose:
                print(f"Шаг {step_number}: {transformer.__name__}")
                print(format_weather(current_weather))
        return current_weather

    def __len__(self) -> int:
        """Возвращает количество преобразователей в конвейере."""
        return len(self._transformers)

    def __iter__(self) -> Iterator[Transformer]:
        """Итерирует по преобразователям в порядке применения."""
        return iter(self._transformers)