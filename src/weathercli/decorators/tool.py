import functools
from typing import Any, Callable
import logging
from ..utils import format_value

logger = logging.getLogger(__name__)


def log_calls(func: Callable[..., Any]) -> Callable[..., Any]:
    """Печатает аргументы и результат каждого вызова функции."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        arguments = [format_value(arg) for arg in args]
        for name, value in kwargs.items():
            arguments.append(f"{name}={format_value(value)}")
        logger.debug(f"Вызов '{func.__name__}' с аргументами: {', '.join(arguments)}")
        result = func(*args, **kwargs)
        logger.debug(f"Результат: {format_value(result)}")
        return result
    return wrapper


def count_calls(func: Callable[..., Any]) -> Callable[..., Any]:
    """Считает вызовы функции в атрибуте call_count."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        wrapper.call_count += 1
        return func(*args, **kwargs)
    wrapper.call_count = 0
    return wrapper


def retry(times: int = 3) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """Повторяет вызов до times раз, затем пробрасывает последнюю ошибку."""
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            last_exception = None
            for attempt in range(times):
                try:
                    return func(*args, **kwargs)
                except Exception as error:
                    last_exception = error
            raise last_exception
        return wrapper
    return decorator

