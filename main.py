### `main.py`
"python"
# !/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import os

# Добавляем пути для импорта модулей
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.ui.main_window import MainWindow
from PySide6 import QtWidgets


def main():
    app = QtWidgets.QApplication(sys.argv)
    app.setApplicationName("DarkShield Vault")
    app.setApplicationVersion("2.0.0")

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == '__main__':
    main()