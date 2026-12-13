"""
Додає папку src у шлях пошуку модулів, щоб працювало `from roads... import ...`
при запуску просто `pytest` з кореня репозиторію.
"""
import os
import sys

SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)
