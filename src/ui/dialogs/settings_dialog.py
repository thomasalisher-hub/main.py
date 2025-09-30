"""Диалог настроек приложения"""

from PySide6 import QtWidgets
from .base_dialog import BaseDialog


class SettingsDialog(BaseDialog):
    """Диалог настроек приложения"""

    def __init__(self, parent=None, current_settings: dict = None):
        super().__init__(parent, "Настройки приложения")
        self.setModal(True)
        self.resize(500, 400)
        self.current_settings = current_settings or {}

        self.init_ui()
        self.apply_theme()

    def init_ui(self):
        layout = QtWidgets.QVBoxLayout(self)

        # Автоблокировка
        lock_group = QtWidgets.QGroupBox("Автоблокировка")
        lock_layout = QtWidgets.QVBoxLayout(lock_group)

        self.auto_lock_cb = QtWidgets.QCheckBox("Включить автоблокировку при бездействии")
        self.auto_lock_cb.setChecked(self.current_settings.get('auto_lock', True))
        lock_layout.addWidget(self.auto_lock_cb)

        timeout_layout = QtWidgets.QHBoxLayout()
        timeout_layout.addWidget(QtWidgets.QLabel("Таймаут блокировки (минуты):"))
        self.timeout_spin = QtWidgets.QSpinBox()
        self.timeout_spin.setRange(1, 120)
        self.timeout_spin.setValue(self.current_settings.get('lock_timeout', 15))
        timeout_layout.addWidget(self.timeout_spin)
        timeout_layout.addStretch()
        lock_layout.addLayout(timeout_layout)

        layout.addWidget(lock_group)

        # Резервное копирование
        backup_group = QtWidgets.QGroupBox("Резервное копирование")
        backup_layout = QtWidgets.QVBoxLayout(backup_group)

        self.backup_on_close_cb = QtWidgets.QCheckBox("Предлагать создать резервную копию при закрытии БД")
        self.backup_on_close_cb.setChecked(self.current_settings.get('backup_on_close', True))
        backup_layout.addWidget(self.backup_on_close_cb)

        layout.addWidget(backup_group)

        # Внешний вид
        appearance_group = QtWidgets.QGroupBox("Внешний вид")
        appearance_layout = QtWidgets.QVBoxLayout(appearance_group)

        theme_layout = QtWidgets.QHBoxLayout()
        theme_layout.addWidget(QtWidgets.QLabel("Тема:"))
        self.theme_combo = QtWidgets.QComboBox()
        self.theme_combo.addItems(["Тёмная", "Светлая"])
        self.theme_combo.setCurrentText("Тёмная" if self.current_settings.get('theme', 'dark') == 'dark' else "Светлая")
        theme_layout.addWidget(self.theme_combo)
        theme_layout.addStretch()
        appearance_layout.addLayout(theme_layout)

        layout.addWidget(appearance_group)

        layout.addStretch()

        # Кнопки
        btn_layout = QtWidgets.QHBoxLayout()
        btn_apply = QtWidgets.QPushButton("Применить")
        btn_cancel = QtWidgets.QPushButton("Отмена")

        btn_apply.clicked.connect(self.accept)
        btn_cancel.clicked.connect(self.reject)

        btn_layout.addStretch()
        btn_layout.addWidget(btn_apply)
        btn_layout.addWidget(btn_cancel)

        layout.addLayout(btn_layout)

    def get_settings(self) -> dict:
        """Получить настройки из формы"""
        return {
            'auto_lock': self.auto_lock_cb.isChecked(),
            'lock_timeout': self.timeout_spin.value(),
            'backup_on_close': self.backup_on_close_cb.isChecked(),
            'theme': 'dark' if self.theme_combo.currentText() == 'Тёмная' else 'light'
        }