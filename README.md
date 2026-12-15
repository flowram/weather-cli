# weathercli

[![Python](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Tests](https://img.shields.io/badge/tests-unittest-green.svg)](tests/)

CLI-утилита для обработки показаний метеостанции: фильтрация осадков,
нормализация давления, перевод температуры, анализ и сводная статистика.
---
## Вариант и предметная область

| Параметр | Значение |
|---|---|
| Лабораторная работа № 8 | **Closure_4** |
| Предметная область | **показания метеостанции** |
| Тип данных на входе | `<str / list[dict] / list[float] / list[str]>` |
| Формат файла | `<.txt / .json>` |
| Пакет | `src/<PACKAGE>/` |

## 3. Обоснование формата входных данных

> **Для .json:** данные — это записи с несколькими полями, поэтому выбран `.json`:
> он сохраняет структуру и типы (числа остаются числами, а не строками).
---

## Структура проекта

```text
weathercli/
├── main.py                      
├── README.md
├── LICENSE
├── requirements.txt
├── .gitignore
├── data/
│   ├── input.json               
│   ├── output.json              
│   └── app.log                  
├── examples/
│   └── demo_usage.sh            
├── tests/
│   ├── __init__.py
│   ├── test_factories.py
│   ├── test_decorators.py
│   ├── test_analyzers.py
│   └── test_pipeline.py
└── src/
    └── weathercli/
        ├── __init__.py          
        ├── cli.py                
        ├── utils.py             
        ├── factories/
        │   ├── __init__.py
        │   └── transforms.py
        ├── decorators/
        │   ├── __init__.py
        │   └── tools.py   
        ├── analyzers/
        │   ├── __init__.py
        │   └── analyzer.py
        └── pipeline/
            ├── __init__.py
            └── processor.py  
```

---

## Установка

Требуется **Python 3.10+**. Внешних зависимостей нет (только стандартная библиотека).

```bash
git clone https://github.com/USERNAME/weathercli.git
cd weathercli

# (опционально) виртуальное окружение
python -m venv .venv
source .venv/bin/activate      # Linux/macOS
# .venv\Scripts\activate       # Windows

pip install -r requirements.txt
```
---
## Использование

Запуск из корня проекта:

```bash
python main.py -i data/input.json --mode stats
```

### Аргументы CLI

| Аргумент | Короткий | Тип | Обязательный | По умолчанию | Назначение |
|---|---|---|---|---|---|
| `--input` | `-i` | `str` | да | — | путь к входному файлу |
| `--output` | `-o` | `str` | нет | `data/output.json` | путь к выходному файлу |
| `--mode` | `-m` | выбор: `process` / `analyze` / `stats` | нет | `process` | режим работы |
| `--verbose` | `-v` | флаг | нет | `False` | подробный вывод шагов конвейера |
| `--help` | `-h` | — | — | — | справка |

### Режимы работы

| Режим | Что делает |
|---|---|
| `process` | Прогоняет данные через конвейер фильтров/преобразователей и пишет результат в файл |
| `analyze` | Применяет преобразователи через `WeatherReport`, показывает историю операций и общее количество значений |
| `stats` | Выводит сводную статистику: всего значений, мин/макс температуры, сумма осадков, среднее давление |

### Специфичные аргументы

| Аргумент | Тип | Фабрика ЛР8 | Назначение |
|---|---|---|---|
| `--min-mm` | `float` | `create_rainfall_filter` | оставить осадки не меньше указанного значения (мм) |
| `--reference` | `float` | `create_pressure_normalizer` | эталонное давление для нормализации |
| `--to-fahrenheit` | флаг | `create_celsius_to_fahrenheit` | перевести температуру из °C в °F |

Если не задан ни один фильтр — выводится предупреждение, данные возвращаются
без изменений (это не ошибка).

---

## Формат входных данных

Входной файл — JSON-объект, где ключ — название показателя, значение — список чисел:

```json
{
  "temperature": [12.5, 14.0, 9.8, 17.2],
  "rainfall": [0.0, 3.2, 7.5, 1.1],
  "pressure": [758, 760, 762, 759]
}
```

Допустимые показатели: `temperature`, `rainfall`, `pressure`. Отсутствующие
показатели просто игнорируются соответствующими преобразователями.

---

## Коды выхода

| Ситуация | Код |
|---|---|
| Успех | `0` |
| Файл не найден / путь — папка / нет прав на чтение | `1` |
| Нет прав на запись выходного файла | `2` |
| Битый JSON / неверная структура данных | `3` |

Проверить код выхода:

```bash
python main.py -i data/missing.json
echo $?    # 1
```

---
## Примеры запуска

Полный набор сценариев — в `examples/demo_usage.sh`:

```bash
bash examples/demo_usage.sh
```

Отдельные команды:

```bash
# справка
python main.py --help

# process: фильтр осадков + подробный вывод
python main.py -i data/input.json --mode process --min-mm 3 -v
#temperature: [0, 10, 25, 30, 15, ... (всего 7)]
#rainfall: [3.0, 7.2, 12.0, 25.5]
#pressure: [755, 760, 770, 748]

# process: °C → °F и нормализация давления
python main.py -i data/input.json --mode process --to-fahrenheit --reference 760
#Результат сохранён: data/output.json
#"temperature": [32.0, 50.0, 77.0, 86.0, 59.0, 41.0, 68.0],
#"rainfall": [0.0, 1.5, 3.0, 7.2, 12.0, 25.5],
#"pressure": [-5.0, 0.0, 10.0, -12.0]

# analyze: история преобразователей
python main.py -i data/input.json --mode analyze --min-mm 5
#Отчёт о погоде:
# temperature: [0, 10, 25, 30, 15, ... (всего 7)]
# rainfall: [7.2, 12.0, 25.5]
# pressure: [755, 760, 770, 748]
#Всего значений: 14
#История: rainfall_filter

# stats: сводная статистика
python main.py -i data/input.json --mode stats
#Всего значений: 17
#Температура, мин: 0
#Температура, макс: 30
#Сумма осадков, мм: 49.2
#Среднее давление: 758.25

# сценарии ошибок
python main.py -i data/missing.json                  # код 1
#[2026-12-01 20:46:40] [INFO] Аргументы: {'input': 'missing.json', 'output': 'data/output.json', 'mode': 'process', 'verbose': False, 'min_mm': None, 'reference': None, 'fahrenheit': False}
#[2026-12-01 20:46:40] [ERROR] Ошибка: файл не найден: missing.json

python main.py -i data/                              # код 1
#[2026-12-01 20:47:19] [INFO] Аргументы: {'input': 'data/', 'output': 'data/output.json', 'mode': 'process', 'verbose': False, 'min_mm': None, 'reference': None, 'fahrenheit': False}
#[2026-12-01 20:47:19] [ERROR] Ошибка: data — это папка, а не файл

python main.py -i data/broken.json                   # код 3
#[2026-12-01 20:55:17] [INFO] Аргументы: {'input': 'data/broken.json', 'output': 'data/output.json', 'mode': 'process', 'verbose': False, 'min_mm': None, 'reference': None, 'fahrenheit': False}
#[2026-12-01 20:55:17] [ERROR] Ошибка: неверный формат данных в data/broken.json: Expecting property name enclosed in double quotes: line 2 column 3 (char 4)

python main.py -i data/input.json -o /root/out.json  # код 2
#[2026-12-01 21:15:59] [ERROR] Ошибка: нет прав на запись: /root/out.json
```
---

## Тесты

```bash
PYTHONPATH=src python -m unittest discover tests -v
```
<img width="1145" height="596" alt="tets" src="https://github.com/user-attachments/assets/92f29eb7-3a6f-47e2-a40c-92dc9efcaafb" />


Покрыты все четыре подпакета (фабрики, декораторы, анализатор, конвейер)

---
## Логирование

Проект использует модуль `logging` (настройка — `src/weathercli/logger.py`,
функция `setup_logging`). Сообщения выводятся в консоль и дописываются
в файл `data/app.log` (режим `"a"`), формат строки:
`[ГГГГ-ММ-ДД ЧЧ:ММ:СС] [УРОВЕНЬ] сообщение`.

| Уровень | Что логируется |
|---|---|
| DEBUG | аргументы запуска, шаги конвейера, вызовы функций с `@log_calls` |
| INFO | запуск, загрузка файла, применённые фильтры, сохранение, завершение |
| WARNING | пустой файл, не заданы фильтры |
| ERROR | нет файла, ошибка формата, нет прав на запись |

Без флага `-v` в консоли видны INFO, WARNING и ERROR, с `-v` — ещё и DEBUG.
В файл всегда пишутся все уровни.

```
python main.py -i data/input.json --mode process --min-mm 3 -v
python main.py -i data/input.json --mode process --min-mm 3
```
---
## Отладка

Баги исправлялись через отладчик IDE, а не через `print()`:

1. Поставить точку останова: клик слева от номера строки (красная точка).
2. Запустить отладку: VS Code — `F5`, PyCharm — `Shift + F9`.
3. Идти по коду пошагово: Step Over (`F10`) и Step Into (`F11`),
   значения переменных смотреть в панели Variables.
4. Без IDE: `python -m pdb файл.py` (команды `n`, `s`, `p переменная`, `c`).

Отчёт об отладке: `REPORT_DEBUGGING.md`.

---
## Профилирование

cProfile и timeit запускаются одним скриптом:

```
python profiling/my_profile.py
```

Результаты сохраняются в `profiling/results/`: `cprofile_process.txt`,
`cprofile_analyze.txt`, `cprofile_stats.txt`, `timeit_results.txt`.
Файлы `*.prof` и `*.out` в репозиторий не попадают.

Отчёт о профилировании: `REPORT_PROFILING.md`.

---
## Тестирование

Тесты написаны на `pytest` (папка `tests/`). Общие фикстуры лежат
в `tests/conftest.py`, настройки pytest — в `pytest.ini`
(путь `src` подключается автоматически, `PYTHONPATH` задавать не нужно).

```
pip install -r requirements.txt
pytest tests/ -v

# только один файл
pytest tests/test_factories.py -v
```

| Файл | Что проверяет |
|---|---|
| `tests/test_factories.py` | фабрики-преобразователи и `create_pipeline` |
| `tests/test_decorators.py` | `log_calls`, `count_calls`, `retry`, `functools.wraps` |
| `tests/test_analyzers.py` | класс `WeatherReport` |
| `tests/test_pipeline.py` | класс `WeatherPipeline` |
| `tests/test_edge_cases.py` | пустые данные, отсутствующий ключ, один элемент, фильтр пропускает всё или ничего, исключения |

## Покрытие кода

```
coverage run -m pytest tests/ -v
coverage report
```

Результат: покрытие 96% (полный вывод и анализ — в `REPORT_COVERAGE.md`).

---
## Ссылка на репозиторий

<https://github.com/USERNAME/weathercli>

---

## Автор

- **ФИО:** Рудаков Александр Иванович
- **Группа:** ИТ-1
- **Вариант Л.Р. № 8:** Closure_4

