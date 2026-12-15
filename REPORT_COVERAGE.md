# Отчёт о покрытии кода

Проект: weather-cli (вариант Closure_4, метеостанция).

- Python: 3.14.4
- pytest: 9.2.0, coverage: 7.18.0
- ОС: Linux

## 1. Команды

```
pip install -r requirements.txt
coverage run -m pytest tests/ -v
coverage report
```

## 2. Результат pytest

Все тесты зелёные:

```
collected 54 items
...
============ 54 passed in 0.43s ============
```

## 3. Вывод `coverage report`

```
Name                                     Stmts   Miss  Cover
------------------------------------------------------------
src/weathercli/__init__.py                   4      0   100%
src/weathercli/analyzers/__init__.py         2      0   100%
src/weathercli/analyzers/analyzer.py        24      1    96%
src/weathercli/decorators/__init__.py        2      0   100%
src/weathercli/decorators/tool.py           36      0   100%
src/weathercli/factories/__init__.py         2      0   100%
src/weathercli/factories/transforms.py      42      0   100%
src/weathercli/pipeline/__init__.py          2      0   100%
src/weathercli/pipeline/processor.py        17      0   100%
src/weathercli/utils.py                     22      7    68%
tests/__init__.py                            4      0   100%
tests/conftest.py                            8      0   100%
tests/test_analyzers.py                     29      0   100%
tests/test_decorators.py                    80      1    99%
tests/test_edge_cases.py                    34      0   100%
tests/test_factories.py                     44      0   100%
tests/test_pipeline.py                      15      0   100%
------------------------------------------------------------
TOTAL                                      367      9    98%
```

Общее покрытие по выводу coverage: **98 %** (требование: не менее 70 %).

В таблицу вместе с пакетом попали и файлы тестов, которые почти всегда
покрыты полностью. Если считать только пакет `src/weathercli`, то из 153
строк не выполнено 8, то есть покрытие **95 %**. Это тоже выше требуемых 70 %.

## 4. Анализ

Модули с наименьшим покрытием и причины:

| Модуль | Покрытие | Не покрыто | Почему |
|---|---|---|---|
| `src/weathercli/utils.py` | 68 % | 7 из 22 строк | Вспомогательный код форматирования вывода: функция `format_weather` (после перехода на `logging` её нигде не вызывают) и ветки `format_value` для словарей и строк. Тесты обращаются к этому модулю только косвенно, через `str(report)` и логирование. |
| `src/weathercli/analyzers/analyzer.py` | 96 % | 1 из 24 строк | Свойство `data`, возвращающее копию данных: оно нужно CLI для режима `stats`, а тесты проверяют анализатор через `len`, `history` и `str`. |
| `tests/test_decorators.py` | 99 % | 1 из 80 строк | Строка `pass` в вспомогательной функции `noop` внутри теста `test_count_calls_starts_from_zero`: функция намеренно не вызывается, тест проверяет счётчик до первого вызова. Это код теста, а не проекта. |

Остальные модули пакета (`factories`, `decorators`, `pipeline` и все
`__init__.py`) покрыты на 100 %.

Вывод: самое слабое место — `utils.py`, и это второстепенный код вывода,
а не логика обработки данных. Чтобы довести покрытие до 100 %, достаточно
добавить 2–3 теста на `format_value` (словарь, строка) и `format_weather` либо
удалить неиспользуемую функцию `format_weather`.

## 5. Состав тестов

| Часть | Файл | Тестовых функций | Запусков pytest |
|---|---|---|---|
| Фабрики | `tests/test_factories.py` | 10 | 16 |
| Декораторы | `tests/test_decorators.py` | 10 | 12 |
| Анализатор | `tests/test_analyzers.py` | 7 | 7 |
| Конвейер | `tests/test_pipeline.py` | 4 | 4 |
| Граничные случаи и исключения | `tests/test_edge_cases.py` | 9 | 15 |
| **Итого** | | **40** | **54** |

Запусков больше, чем функций, потому что тесты с `@pytest.mark.parametrize`
выполняются по одному разу для каждого набора параметров.
