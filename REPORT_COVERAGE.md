# Отчёт о покрытии кода

## 1. Команды

```
pip install -r requirements.txt
coverage erase
coverage run -m pytest tests/ -v
coverage report -m
```

Настройки `coverage` лежат в `.coveragerc` (`source = src`: измеряется
только пакет, без файлов тестов).

## 2. Результат pytest

Все тесты зелёные:

```
collected 71 items
...
============ 71 passed in 0.30s ============
```

## 3. Вывод `coverage report -m`

```
Name                                     Stmts   Miss  Cover   Missing
----------------------------------------------------------------------
src/weathercli/__init__.py                   4      0   100%
src/weathercli/analyzers/__init__.py         2      0   100%
src/weathercli/analyzers/analyzer.py        24      1    96%   40
src/weathercli/cli.py                      142      4    97%   97, 193, 206, 223
src/weathercli/decorators/__init__.py        2      0   100%
src/weathercli/decorators/tool.py           36      0   100%
src/weathercli/factories/__init__.py         2      0   100%
src/weathercli/factories/transforms.py      42      0   100%
src/weathercli/logger.py                    17      0   100%
src/weathercli/pipeline/__init__.py          2      0   100%
src/weathercli/pipeline/processor.py        17      0   100%
src/weathercli/utils.py                     22      7    68%   12-16, 25, 31-34
----------------------------------------------------------------------
TOTAL                                      312     12    96%
```

Общее покрытие: **96 %**. Выполнено 300 строк
из 312.

## 4. Анализ

Модули с наименьшим покрытием и причины:

| Модуль | Покрытие | Не покрыто | Почему |
|---|---|---|---|
| `src/weathercli/utils.py` | 68 % | 7 из 22 строк (12–16, 25, 31–34) | Вспомогательный код форматирования вывода: ветка `format_value` для словарей (12–16), ветка для строк (25) и функция `format_weather` (31–34), которую после перехода на `logging` нигде не вызывают. Тесты обращаются к модулю только косвенно, через `str(report)` и логирование. |
| `src/weathercli/cli.py` | 97 % | 4 из 142 строк (97, 193, 206, 223) | Редкие ветки, которые тесты не выполняют, например обработка `PermissionError` (права доступа в тестах не воспроизводятся) и строка запуска `sys.exit(main())`: тесты вызывают `main()` напрямую, а не как скрипт. |
| `src/weathercli/analyzers/analyzer.py` | 96 % | 1 из 24 строк (40) | Свойство `data`, возвращающее копию данных: оно нужно режиму `stats`, а тесты проверяют анализатор через `len`, `history` и `str`. |

Остальные модули пакета, включая `logger.py`, покрыты на 100 %. `logger.py`
выполняется через вызовы `cli.main()`, потому что `main()` настраивает
логирование в начале работы.

Вывод: слабое место — `utils.py`, и это второстепенный код вывода, а не
логика обработки данных. Чтобы довести покрытие до 100 %, достаточно добавить
2–3 теста на `format_value` (словарь, строка) и `format_weather` либо удалить
неиспользуемую функцию `format_weather`.

## 5. Состав тестов

| Часть | Файл | Тестовых функций | Запусков pytest |
|---|---|---|---|
| Фабрики | `tests/test_factories.py` | 10 | 16 |
| Декораторы | `tests/test_decorators.py` | 10 | 12 |
| Анализатор | `tests/test_analyzers.py` | 7 | 7 |
| Конвейер | `tests/test_pipeline.py` | 4 | 4 |
| Граничные случаи и исключения | `tests/test_edge_cases.py` | 9 | 15 |
| CLI | `tests/test_cli.py` | 15 | 17 |
| **Итого** | | **55** | **71** |

Запусков больше, чем функций, потому что тесты с `@pytest.mark.parametrize`
выполняются по одному разу для каждого набора параметров.
