"""Профилирование проекта: cProfile и timeit.

Запуск из любой папки:
    python profiling/my_profile.py

Результаты сохраняются в profiling/results/:
    cprofile_process.txt, cprofile_analyze.txt, cprofile_stats.txt,
    timeit_results.txt.
"""

import cProfile
import io
import logging
import pstats
import sys
import timeit
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

OUT_DIR = ROOT / "profiling" / "results"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Логи в консоль во время профилирования не нужны
logging.getLogger("weathercli").addHandler(logging.NullHandler())

from weathercli.pipeline.processor import WeatherPipeline
from weathercli.analyzers.analyzer import WeatherReport
from weathercli.factories import (  # noqa: E402
    create_celsius_to_fahrenheit,
    create_pipeline,
    create_pressure_normalizer,
    create_rainfall_filter,
)

# Малый набор (как в data/input.json) и большой — для заметной нагрузки
SMALL = {
    "temperature": [0, 10, 25, 30, 15, 5, 20],
    "rainfall": [0.0, 1.5, 3.0, 7.2, 12.0, 25.5],
    "pressure": [755, 760, 770, 748],
}
BIG_SIZE = 10000
BIG = {
    "temperature": [float(i % 40) for i in range(BIG_SIZE)],
    "rainfall": [(i % 30) / 2 for i in range(BIG_SIZE)],
    "pressure": [740 + i % 40 for i in range(BIG_SIZE)],
}

PROFILE_REPEATS = 100  # сколько раз прогнать режим под cProfile
TIMEIT_NUMBER = 1000   # число вызовов на малом наборе
TIMEIT_NUMBER_BIG = 100  # число вызовов на большом наборе


def build_transformers():
    """Три преобразователя, как в режимах process и analyze."""
    return [
        create_celsius_to_fahrenheit(),
        create_rainfall_filter(3.0),
        create_pressure_normalizer(760),
    ]


def run_process_mode(data):
    """Режим process: конвейер из трёх преобразователей."""
    return WeatherPipeline(build_transformers()).process(data)


def run_analyze_mode(data):
    """Режим analyze: анализатор, три преобразователя, отчёт и история."""
    report = WeatherReport(data)
    for transformer in build_transformers():
        report(transformer)
    str(report)
    len(report)
    report.history()


def run_stats_mode(data):
    """Режим stats: сводная статистика по данным."""
    len(WeatherReport(data))
    temperature = data.get("temperature", [])
    if temperature:
        min(temperature)
        max(temperature)
    rainfall = data.get("rainfall", [])
    if rainfall:
        round(sum(rainfall), 2)
    pressure = data.get("pressure", [])
    if pressure:
        round(sum(pressure) / len(pressure), 2)


MODES = {
    "process": run_process_mode,
    "analyze": run_analyze_mode,
    "stats": run_stats_mode,
}


# ============================================================
# cProfile
# ============================================================

def run_cprofile(name, func, data, repeats=PROFILE_REPEATS):
    """Профилирует func(data) repeats раз, пишет отчёт, возвращает время."""
    profiler = cProfile.Profile()
    profiler.enable()
    for _ in range(repeats):
        func(data)
    profiler.disable()

    if name == "process":
        profiler.dump_stats(str(OUT_DIR / "process.prof"))

    stream = io.StringIO()
    stats = pstats.Stats(profiler, stream=stream).strip_dirs()
    stream.write(f"Режим {name}: {repeats} прогонов, "
                 f"{BIG_SIZE * 3} значений на прогон\n\n")
    stream.write("--- Топ-20 по cumulative ---\n")
    stats.sort_stats("cumulative").print_stats(20)
    stream.write("\n--- Топ-5 по tottime (собственное время) ---\n")
    stats.sort_stats("tottime").print_stats(5)
    text = stream.getvalue()
    (OUT_DIR / f"cprofile_{name}.txt").write_text(text, encoding="utf-8")
    return stats.total_tt


def run_timeit():
    """Измеряет время ключевых операций, возвращает текст результатов."""
    results = []

    def measure(label, stmt, number):
        elapsed = timeit.timeit(stmt=stmt, number=number)
        results.append(f"{label}: {number} вызовов -> {elapsed:.6f} сек "
                       f"({elapsed / number * 1e6:.3f} мкс/вызов)")

    rainfall_filter = create_rainfall_filter(3.0)
    to_fahrenheit = create_celsius_to_fahrenheit()
    normalizer = create_pressure_normalizer(760)
    pipeline = create_pipeline(build_transformers())

    results.append("# Отдельные фабрики и конвейер (малый набор)")
    measure("rainfall_filter(SMALL)",
            lambda: rainfall_filter(SMALL), TIMEIT_NUMBER)
    measure("celsius_to_fahrenheit(SMALL)",
            lambda: to_fahrenheit(SMALL), TIMEIT_NUMBER)
    measure("pressure_normalizer(SMALL)",
            lambda: normalizer(SMALL), TIMEIT_NUMBER)
    measure("create_pipeline([3 шага])(SMALL)",
            lambda: pipeline(SMALL), TIMEIT_NUMBER)

    results.append("")
    results.append(f"# Большой набор ({BIG_SIZE * 3} значений)")
    measure("rainfall_filter(BIG)",
            lambda: rainfall_filter(BIG), TIMEIT_NUMBER_BIG)
    measure("celsius_to_fahrenheit(BIG)",
            lambda: to_fahrenheit(BIG), TIMEIT_NUMBER_BIG)
    measure("pressure_normalizer(BIG)",
            lambda: normalizer(BIG), TIMEIT_NUMBER_BIG)
    measure("create_pipeline([3 шага])(BIG)",
            lambda: pipeline(BIG), TIMEIT_NUMBER_BIG)

    results.append("")
    results.append("# Сравнение режимов")
    for mode, func in MODES.items():
        measure(f"режим {mode} (SMALL)",
                lambda f=func: f(SMALL), TIMEIT_NUMBER)
    for mode, func in MODES.items():
        measure(f"режим {mode} (BIG)",
                lambda f=func: f(BIG), TIMEIT_NUMBER_BIG)

    text = "\n".join(results)
    (OUT_DIR / "timeit_results.txt").write_text(text, encoding="utf-8")
    return text


def main():
    """Запускает cProfile для трёх режимов, затем timeit."""
    totals = {}
    for mode, func in MODES.items():
        print(f"=== cProfile: режим {mode} ===")
        totals[mode] = run_cprofile(mode, func, BIG)
        print(f"  -> profiling/results/cprofile_{mode}.txt")

    print("\nСравнение режимов (cProfile, "
          f"{PROFILE_REPEATS} прогонов на BIG), сек:")
    for mode, total in totals.items():
        print(f"  {mode:<8} {total:.4f}")

    print("\n=== timeit ===")
    print(run_timeit())
    print(f"\nФайлы сохранены в: {OUT_DIR}")


if __name__ == "__main__":
    main()
