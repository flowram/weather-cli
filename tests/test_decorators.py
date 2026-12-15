import logging

import pytest

from weathercli.decorators import count_calls, log_calls, retry


def test_log_calls_returns_function_result():
    @log_calls
    def double(x):
        return x * 2

    assert double(21) == 42


def test_log_calls_logs_call_arguments_and_result(caplog):
    @log_calls
    def double(x):
        return x * 2

    with caplog.at_level(logging.DEBUG):
        double(21)
    assert "double" in caplog.text
    assert "21" in caplog.text
    assert "42" in caplog.text


def test_log_calls_logs_keyword_arguments(caplog):
    @log_calls
    def double(x):
        return x * 2

    with caplog.at_level(logging.DEBUG):
        double(x=5)
    assert "x=5" in caplog.text


def test_count_calls_increments_counter_on_each_call():
    @count_calls
    def add(a, b):
        return a + b

    add(1, 2)
    add(3, 4)
    assert add.call_count == 2


def test_count_calls_starts_from_zero():
    @count_calls
    def noop():
        pass

    assert noop.call_count == 0


def test_count_calls_counters_of_different_functions_are_independent():
    @count_calls
    def first():
        pass

    @count_calls
    def second():
        pass

    first()
    first()
    second()
    assert (first.call_count, second.call_count) == (2, 1)


def test_retry_succeeds_after_several_failures():
    attempts = []

    @retry(times=3)
    def flaky():
        attempts.append(1)
        if len(attempts) < 3:
            raise ValueError("temporary error")
        return "ok"

    assert flaky() == "ok"
    assert len(attempts) == 3


def test_retry_does_not_repeat_successful_call():
    attempts = []

    @retry(times=3)
    def stable():
        attempts.append(1)
        return "ok"

    stable()
    assert len(attempts) == 1


def test_retry_raises_last_exception_after_all_attempts_fail():
    attempts = []

    @retry(times=3)
    def broken():
        attempts.append(1)
        raise TypeError("always fails")

    with pytest.raises(TypeError, match="always fails"):
        broken()
    assert len(attempts) == 3


@pytest.mark.parametrize(
    "decorator",
    [count_calls, log_calls, retry(times=2)],
    ids=["count_calls", "log_calls", "retry"],
)
def test_decorators_preserve_function_name_and_docstring(decorator):
    def sample():
        """Документация sample."""
    wrapped = decorator(sample)
    assert wrapped.__name__ == "sample"
    assert wrapped.__doc__ == "Документация sample."