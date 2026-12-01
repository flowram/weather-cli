"""Вся логика CLI и обработки живёт в weathercli/main.py,
здесь только подключение пути и вызов main()."""
import sys

from src.weathercli.cli import main

if __name__ == "__main__":
    sys.exit(main())