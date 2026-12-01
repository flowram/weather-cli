"""weathercli — пакет для обработки показаний метеостанции."""

__version__ = "1.0,0"

from .analyzers import analyzer
from .pipeline import processor

__all__ = ["analyzer", "processor", "__version__"]