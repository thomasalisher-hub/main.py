"""Диалог прогресса"""

from PySide6 import QtWidgets
from .base_dialog import BaseDialog


class ProgressDialog(BaseDialog):
    """Диалог прогресса для длительных операций"""

    def __init__(self, title: str = "Обработка...", parent=None):
        super().__init__(parent, title)
        self.setModal(True)
        self.resize(400, 100)

        layout = QtWidgets.QVBoxLayout(self)

        self.label = QtWidgets.QLabel("Выполняется операция...")
        layout.addWidget(self.label)

        self.progress = QtWidgets.QProgressBar()
        self.progress.setRange(0, 0)  # indeterminate
        layout.addWidget(self.progress)

        self.apply_theme()

    def set_message(self, message: str):
        """Установка сообщения"""
        self.label.setText(message)