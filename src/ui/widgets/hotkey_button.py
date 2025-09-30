"""Кнопка с отображением горячей клавиши"""

from PySide6 import QtWidgets


class HotkeyButton(QtWidgets.QPushButton):
    def __init__(self, text: str, hotkey: str = "", parent=None):
        super().__init__(text, parent)
        self.hotkey = hotkey
        self.update_display()

    def update_display(self):
        """Обновление отображения горячей клавиши"""
        if self.hotkey:
            self.setToolTip(f"{self.hotkey}")