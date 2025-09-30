"""Базовый класс для диалогов"""

from PySide6 import QtWidgets
from ...core.services.config_service import ConfigService


class BaseDialog(QtWidgets.QDialog):
    """Базовый класс для всех диалогов с общей функциональностью"""

    def __init__(self, parent=None, title: str = ""):
        super().__init__(parent)
        self.config = ConfigService()
        self.setWindowTitle(title)
        self.setModal(True)

    def apply_theme(self):
        """Применяет текущую тему к диалогу"""
        theme = self.config.get('theme', 'dark')
        from ..utils.theme_manager import ThemeManager
        ThemeManager.apply_theme(self, theme)