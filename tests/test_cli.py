"""Тесты CLI (weathercli.cli): режимы, аргументы, коды выхода, логирование."""

import json
import logging
import sys

import pytest

from weathercli import cli

WEATHER = {
    "temperature": [0, 10, 25, 30, 15, 5, 20],
    "rainfall": [0.0, 1.5, 3.0, 7.2, 12.0, 25.5],
    "pressure": [755, 760, 770, 748],
}


@pytest.fixture(autouse=True)
def reset_package_logger():
    """После каждого теста снимает обработчики логгера пакета.

    Их добавляет setup_logging; без очистки тесты влияли бы друг на друга.
    """
    logger = logging.getLogger("weathercli")
    old_level = logger.level
    yield
    for handler in list(logger.handlers):
        handler.close()
        logger.removeHandler(handler)
    logger.setLevel(old_level)


@pytest.fixture
def workdir(tmp_path, monkeypatch):
    """Временная рабочая папка с входным файлом input.json."""
    monkeypatch.chdir(tmp_path)
    text = json.dumps(WEATHER)
    (tmp_path / "input.json").write_text(text, encoding="utf-8")
    return tmp_path


@pytest.fixture
def run_cli(workdir, monkeypatch):
    """Запускает cli.main() с заданными аргументами, возвращает код выхода."""
    def run(*args):
        monkeypatch.setattr(sys, "argv", ["main.py", *args])
        return cli.main()
    return run


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


# ---------- режим process ----------

def test_process_mode_filters_rainfall_and_writes_output(workdir, run_cli):
    code = run_cli("-i", "input.json", "-o", "result.json", "--min-mm", "3")
    assert code == 0
    assert read_json(workdir / "result.json")["rainfall"] == [
        3.0, 7.2, 12.0, 25.5]


def test_process_mode_applies_fahrenheit_and_reference(workdir, run_cli):
    run_cli("-i", "input.json", "-o", "result.json",
            "--fahrenheit", "--reference", "760")
    result = read_json(workdir / "result.json")
    assert result["temperature"][0] == 32.0
    assert result["pressure"][0] == -5


def test_process_mode_without_filters_keeps_data_unchanged(workdir, run_cli):
    run_cli("-i", "input.json", "-o", "result.json")
    assert read_json(workdir / "result.json") == WEATHER


def test_process_mode_writes_to_default_output_path(workdir, run_cli):
    run_cli("-i", "input.json", "--min-mm", "3")
    assert (workdir / "data" / "output.json").exists()


# ---------- режимы analyze и stats ----------

def test_analyze_mode_prints_applied_transformers(run_cli, capsys):
    code = run_cli("-i", "input.json", "-m", "analyze",
                   "--fahrenheit", "--min-mm", "3")
    out = capsys.readouterr().out
    assert code == 0
    assert "celsius_to_fahrenheit" in out
    assert "rainfall_filter" in out


def test_analyze_mode_without_filters_lists_no_transformers(run_cli, capsys):
    run_cli("-i", "input.json", "-m", "analyze")
    out = capsys.readouterr().out
    assert "celsius_to_fahrenheit" not in out
    assert "rainfall_filter" not in out


def test_stats_mode_prints_summary(run_cli, capsys):
    code = run_cli("-i", "input.json", "-m", "stats")
    out = capsys.readouterr().out
    assert code == 0
    assert "17" in out
    assert "49.2" in out
    assert "758.25" in out


# ---------- логирование и --verbose ----------

def test_verbose_flag_shows_debug_messages_in_console(run_cli, capsys):
    run_cli("-i", "input.json", "--min-mm", "3", "-v")
    assert "[DEBUG]" in capsys.readouterr().err


def test_without_verbose_console_hides_debug_messages(run_cli, capsys):
    run_cli("-i", "input.json", "--min-mm", "3")
    err = capsys.readouterr().err
    assert "[INFO]" in err
    assert "[DEBUG]" not in err


def test_log_file_is_appended_on_every_run(workdir, run_cli):
    log_file = workdir / "data" / "app.log"
    run_cli("-i", "input.json", "-m", "stats")
    first_run = log_file.read_text(encoding="utf-8").splitlines()
    run_cli("-i", "input.json", "-m", "stats")
    second_run = log_file.read_text(encoding="utf-8").splitlines()
    assert second_run[:len(first_run)] == first_run
    assert len(second_run) > len(first_run)


# ---------- ошибки и коды выхода ----------

def test_cli_returns_1_when_input_file_is_missing(run_cli):
    assert run_cli("-i", "missing.json") == 1


def test_cli_returns_1_when_input_path_is_directory(workdir, run_cli):
    (workdir / "folder").mkdir()
    assert run_cli("-i", "folder") == 1


@pytest.mark.parametrize("content", [
    "{ broken json",
    "[1, 2, 3]",
    '{"temperature": "abc"}',
], ids=["broken_json", "not_an_object", "values_not_numbers"])
def test_cli_returns_3_for_invalid_data_format(workdir, run_cli, content):
    (workdir / "bad.json").write_text(content, encoding="utf-8")
    assert run_cli("-i", "bad.json") == 3


def test_cli_returns_0_for_empty_file(workdir, run_cli):
    (workdir / "empty.json").write_text("", encoding="utf-8")
    assert run_cli("-i", "empty.json", "-m", "stats") == 0


def test_cli_returns_2_when_output_cannot_be_written(workdir, run_cli):
    (workdir / "blocker").write_text("я файл, а не папка", encoding="utf-8")
    assert run_cli("-i", "input.json", "-o", "blocker/out.json") == 2
