"""Сервис управления настройками"""

from PySide6 import QtCore
from typing import Any, Dict


class ConfigService:
    """Сервис для управления настройками приложения"""

    def __init__(self):
        self.settings = QtCore.QSettings("DarkShield", "PasswordManager")

    def get(self, key: str, default: Any = None) -> Any:
        """Получение значения настройки"""
        value = self.settings.value(key, default)

        # Преобразование типов для стандартных значений
        if value is not None:
            if isinstance(default, bool):
                if isinstance(value, str):
                    return value.lower() == 'true'
                return bool(value)
            elif isinstance(default, int):
                try:
                    return int(value)
                except (ValueError, TypeError):
                    return default
        return value

    def set(self, key: str, value: Any):
        """Установка значения настройки"""
        self.settings.setValue(key, value)

    def get_all_settings(self) -> Dict[str, Any]:
        """Получить все настройки"""
        return {
            'auto_lock': self.get('auto_lock', True),
            'lock_timeout': self.get('lock_timeout', 15),
            'backup_on_close': self.get('backup_on_close', True),
            'theme': self.get('theme', 'dark')
        }

    def update_settings(self, new_settings: Dict[str, Any]):
        """Обновить настройки"""
        for key, value in new_settings.items():
            self.set(key, value)

    def get_hotkeys(self) -> Dict[str, str]:
        """Получение горячих клавиш"""
        from ...config.constants import DEFAULT_HOTKEYS
        hotkeys = {}
        for key, default in DEFAULT_HOTKEYS.items():
            hotkeys[key] = self.get(f"hotkeys/{key}", default)
        return hotkeys

    def save_hotkeys(self, hotkeys: Dict[str, str]):
        """Сохранение горячих клавиш"""
        for key, value in hotkeys.items():
            self.set(f"hotkeys/{key}", value)