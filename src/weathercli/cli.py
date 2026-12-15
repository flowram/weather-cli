import argparse
import functools
import json
import logging
from typing import Any
import sys
from pathlib import Path
from . import __version__
from .analyzers import WeatherReport
from .pipeline import WeatherPipeline
from .factories import (
    create_celsius_to_fahrenheit,
    create_pressure_normalizer,
    create_rainfall_filter,
)
from .logger import setup_logging

LOG_PATH = Path("data") / "app.log"
logger = logging.getLogger("weathercli")

EXAMPLES = """примеры:
  python main.py -i data/input.json --mode process --min-mm 3 -v
  python main.py -i data/input.json --mode process --fahrenheit --reference 760
  python main.py -i data/input.json --mode analyze --min-mm 5
  python main.py -i data/input.json --mode stats
"""


def parse_args() -> argparse.Namespace:
    """Разбирает аргументы командной строки."""
    parser = argparse.ArgumentParser(
        description="Обработка показаний метеостанции из JSON-файла.",
        epilog=EXAMPLES,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "-i", "--input", type=str, required=True,
        help="путь к входному файлу",
    )
    parser.add_argument(
        "-o", "--output", type=str, default="data/output.json",
        help="путь к выходному файлу (по умолчанию: %(default)s)",
    )
    parser.add_argument(
        "-m", "--mode", type=str, choices=["process", "analyze", "stats"],
        default="process",
        help="режим работы (по умолчанию: %(default)s)",
    )
    parser.add_argument(
        "-v", "--verbose", action="store_true",
        help="подробный вывод[DEBUG]",
    )
    parser.add_argument(
        "--min-mm", type=float, default=None,
        help="оставить осадки не меньше указанного значения, мм",
    )
    parser.add_argument(
        "--reference", type=float, default=None,
        help="эталонное давление для нормализации",
    )
    parser.add_argument(
        "--fahrenheit", action="store_true",
        help="перевести температуру из Цельсия в Фаренгейты",
    )
    return parser.parse_args()

def load_data(path: Path) -> dict:
    """Читает и проверяет данные"""
    if path.is_dir():
        raise IsADirectoryError(str(path))
    text = path.read_text(encoding="utf-8")
    if not text.strip():
        logger.warning(f"Файл пустой: {path}")
        return {}
    data = json.loads(text)
    if not isinstance(data, dict):
        raise ValueError("Ожидался json")
    for key, values in data.items():
        if not isinstance(values, list) or not all(isinstance(x, (int, float)) for x in values):
            raise ValueError(f"Показатель {key} должен быть списокм чисел")
    logger.info(f"Загружен файл: {path}, ({len(text)} символов)")
    return data


def _compact_list_dumps(data: Any, indent: int = 2) -> str:
    """JSON с отступами, но списки чисел — в одну строку."""
    placeholders: dict[str, str] = {}
    def replacer(obj):
        if isinstance(obj, list) and all(
            isinstance(x, (int, float)) for x in obj
        ):
            key = f"LIST_{len(placeholders)}"
            placeholders[key] = json.dumps(obj, ensure_ascii=False)
            return key
        if isinstance(obj, dict):
            return {k: replacer(v) for k, v in obj.items()}
        return obj
    skeleton = json.dumps(replacer(data), ensure_ascii=False, indent=indent)
    for key, compact in placeholders.items():
        skeleton = skeleton.replace(f'"{key}"', compact)
    return skeleton

def save_data(data: dict, path: Path) -> None:
    """Записывает результат в JSON, создавая папку при необходимости."""
    path.parent.mkdir(parents=True, exist_ok=True)
    text = _compact_list_dumps(data, indent=2)
    path.write_text(text, encoding="utf-8")


def report_error(message: str, code: int) -> int:
    """Печатает ошибку, пишет её в журнал и возвращает код выхода."""
    logger.error(message)
    return code


def log_step(transformer):
    """Оборачивает преобразователь: пишет в журнал фильтр и объём после него."""
    @functools.wraps(transformer)
    def wrapper(weather):
        result = transformer(weather)
        logger.info(f"Применён фильтр: {transformer.__name__}, "
                  f"значений после: {len(WeatherReport(result))}")
        return result
    return wrapper


def build_filters(args: argparse.Namespace) -> list:
    """Собирает преобразователи из фабрик по заданным аргументам."""
    filters = []
    if args.fahrenheit:
        filters.append(create_celsius_to_fahrenheit())
    if args.min_mm is not None:
        filters.append(create_rainfall_filter(args.min_mm))
    if args.reference is not None:
        filters.append(create_pressure_normalizer(args.reference))
    return [log_step(transformer) for transformer in filters]


def mode_process(data: dict, args: argparse.Namespace) -> dict:
    """Собирает конвейер из фабрик по аргументам и применяет его."""
    filters = build_filters(args)
    if not filters:
        logger.warning("Фильтры не заданы — возвращаю исходные данные")
        return data
    return WeatherPipeline(filters).process(data)


def mode_analyze(data: dict, args: argparse.Namespace) -> None:
    """Применяет преобразователи через анализатор, показывает историю."""
    filters = build_filters(args)
    if not filters:
        logger.warning("Фильтры не заданы — данные без изменений")
    report = WeatherReport(data)
    for transformer in filters:
        report(transformer)
    print(report)
    print("Всего значений:", len(report))
    print("История:", ", ".join(report.history()) or "пусто")


def mode_stats(data: dict, args: argparse.Namespace) -> None:
    """Выводит сводную статистику по данным."""
    print("Всего значений:", len(WeatherReport(data)))
    temperature = data.get("temperature", [])
    if temperature:
        print("Температура, мин:", min(temperature))
        print("Температура, макс:", max(temperature))
    rainfall = data.get("rainfall", [])
    if rainfall:
        print("Сумма осадков, мм:", round(sum(rainfall), 2))
    pressure = data.get("pressure", [])
    if pressure:
        print("Среднее давление:", round(sum(pressure) / len(pressure), 2))


def main() -> int:
    """Связывает всё воедино и возвращает код выхода."""
    args = parse_args()
    setup_logging(LOG_PATH, args.verbose)
    logger.info(f"Запуск weathercli {__version__}")
    logger.debug(f"Аргументы: {vars(args)}")
    input_path = Path(args.input)
    output_path = Path(args.output)

    try:
        data = load_data(input_path)
    except FileNotFoundError:
        return report_error(f"Ошибка: файл не найден: {input_path}", 1)
    except IsADirectoryError:
        return report_error(
            f"Ошибка: {input_path} — это папка, а не файл", 1)
    except PermissionError:
        return report_error(
            f"Ошибка: нет прав на чтение файла: {input_path}", 1)
    except ValueError as error:  # JSON и UnicodeDecodeError — тоже ValueError
        return report_error(
            f"Ошибка: неверный формат данных в {input_path}: {error}", 3)

    logger.info(f"Режим работы: {args.mode}")
    if args.mode == "process":
        result = mode_process(data, args)
        logger.info("Обработка завершена")
        try:
            save_data(result, output_path)
        except PermissionError:
            return report_error(
                f"Ошибка: нет прав на запись: {output_path}", 2)
        except OSError as error:
            return report_error(
                f"Ошибка записи в {output_path}: {error}", 2)
        logger.info(f"Результат сохранён: {output_path}")
    elif args.mode == "analyze":
        mode_analyze(data, args)
        logger.info("Обработка завершена")
    else:
        mode_stats(data, args)
        logger.info("Обработка завершена")

    logger.info("Завершение работы, код выхода 0")
    return 0

if __name__ == "__main__":
    sys.exit(main())