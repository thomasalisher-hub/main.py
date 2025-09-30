"""Виджет таблицы записей"""

from PySide6 import QtWidgets, QtCore, QtGui
from ...core.database.models import PasswordEntry
from ...config.constants import MARKER_EMOJIS, MARKER_TOOLTIPS
from ..utils.ui_helpers import format_date


class EntriesTableWidget(QtWidgets.QTableWidget):
    """Таблица для отображения записей паролей"""

    def __init__(self, parent=None):
        super().__init__(0, 9, parent)  # 9 столбцов
        self.setHorizontalHeaderLabels(["●", "ID", "Тип", "Логин", "Домен", "Пароль", "Теги", "Создано", "Обновлено"])
        self.setSortingEnabled(True)
        self.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        self.setAlternatingRowColors(True)

        # Настройка заголовка
        header = self.horizontalHeader()
        header.setSectionResizeMode(QtWidgets.QHeaderView.Interactive)
        self.setColumnWidth(0, 40)  # Маркер
        self.setColumnWidth(1, 60)  # ID
        self.setColumnWidth(2, 120)  # Тип
        self.setColumnWidth(3, 150)  # Логин
        self.setColumnWidth(4, 180)  # Домен
        self.setColumnWidth(5, 150)  # Пароль
        self.setColumnWidth(6, 150)  # Теги
        self.setColumnWidth(7, 140)  # Создано
        self.setColumnWidth(8, 140)  # Обновлено

    def update_entries(self, entries: list[PasswordEntry], show_passwords: bool = False):
        """Обновление данных таблицы"""
        self.setSortingEnabled(False)
        self.setRowCount(0)

        for entry in entries:
            row = self.rowCount()
            self.insertRow(row)

            # Маркер
            marker_item = self._create_marker_item(entry)
            self.setItem(row, 0, marker_item)

            # ID
            id_item = self._create_id_item(entry)
            self.setItem(row, 1, id_item)

            # Тип аккаунта
            type_item = QtWidgets.QTableWidgetItem(entry.account_type)
            self.setItem(row, 2, type_item)

            # Логин
            username_item = QtWidgets.QTableWidgetItem(entry.username)
            self.setItem(row, 3, username_item)

            # Домен
            domain_item = QtWidgets.QTableWidgetItem(entry.domain)
            self.setItem(row, 4, domain_item)

            # Пароль
            password_item = self._create_password_item(entry, show_passwords)
            self.setItem(row, 5, password_item)

            # Теги
            tags_item = QtWidgets.QTableWidgetItem(entry.tags)
            self.setItem(row, 6, tags_item)

            # Даты
            created_item = QtWidgets.QTableWidgetItem(format_date(entry.created_at))
            created_item.setTextAlignment(QtCore.Qt.AlignCenter)
            self.setItem(row, 7, created_item)

            updated_item = QtWidgets.QTableWidgetItem(format_date(entry.updated_at))
            updated_item.setTextAlignment(QtCore.Qt.AlignCenter)
            self.setItem(row, 8, updated_item)

        self.setSortingEnabled(True)

    def _create_marker_item(self, entry: PasswordEntry) -> QtWidgets.QTableWidgetItem:
        """Создание элемента маркера"""
        marker_color = entry.marker_color or ''
        marker_emoji = MARKER_EMOJIS.get(marker_color, "⚪")

        item = QtWidgets.QTableWidgetItem(marker_emoji)
        item.setData(QtCore.Qt.UserRole, entry.id)
        item.setTextAlignment(QtCore.Qt.AlignCenter)
        item.setFont(QtGui.QFont("Segoe UI Emoji", 12))
        item.setToolTip(MARKER_TOOLTIPS.get(marker_color, "Без маркера"))

        # Цвет фона для маркера
        if marker_color == "red":
            item.setBackground(QtGui.QColor(80, 30, 30))
        elif marker_color == "yellow":
            item.setBackground(QtGui.QColor(80, 80, 30))
        elif marker_color == "green":
            item.setBackground(QtGui.QColor(30, 80, 30))
        else:
            item.setBackground(QtGui.QColor(60, 60, 60))

        return item

    def _create_id_item(self, entry: PasswordEntry) -> QtWidgets.QTableWidgetItem:
        """Создание элемента ID"""
        item = QtWidgets.QTableWidgetItem(str(entry.id))
        item.setData(QtCore.Qt.UserRole, entry.id)
        item.setTextAlignment(QtCore.Qt.AlignCenter)
        item.setFont(QtGui.QFont("Arial", 9, QtGui.QFont.Bold))
        return item

    def _create_password_item(self, entry: PasswordEntry, show_passwords: bool) -> QtWidgets.QTableWidgetItem:
        """Создание элемента пароля"""
        if show_passwords:
            pw_text = entry.password or ""
        else:
            pw_text = "•" * max(6, len(entry.password or ""))

        item = QtWidgets.QTableWidgetItem(pw_text)
        item.setData(QtCore.Qt.UserRole, entry.password)
        item.setFont(QtGui.QFont("Courier", 9))
        return item

    def get_selected_entry_id(self) -> int:
        """Получение ID выбранной записи"""
        selected_items = self.selectedItems()
        if not selected_items:
            return -1

        row = selected_items[0].row()
        id_item = self.item(row, 1)
        return id_item.data(QtCore.Qt.UserRole) if id_item else -1