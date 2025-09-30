"""Диалог добавления/редактирования записей"""

from PySide6 import QtWidgets, QtCore
from ...core.database.models import PasswordEntry
from ...config.constants import DEFAULT_ACCOUNT_TYPES, COLOR_MARKERS
from .base_dialog import BaseDialog
from .password_generator import PasswordGeneratorDialog


class AddEditDialog(BaseDialog):
    """Диалог добавления и редактирования записей"""

    def __init__(self, parent=None, entry: PasswordEntry = None,
                 account_types: list = None, existing_tags: list = None,
                 existing_domains: list = None):
        title = "Редактировать запись" if entry else "Добавить запись"
        super().__init__(parent, title)

        self.entry = entry
        self.account_types = account_types or DEFAULT_ACCOUNT_TYPES
        self.existing_tags = existing_tags or []
        self.existing_domains = existing_domains or []

        self.resize(600, 500)
        self.init_ui()
        self.apply_theme()

        if self.entry:
            self._populate_from_entry()

    def init_ui(self):
        layout = QtWidgets.QVBoxLayout(self)
        form = QtWidgets.QFormLayout()

        self.account_combo = QtWidgets.QComboBox()
        self.account_combo.addItems(self.account_types)
        form.addRow("Тип аккаунта:", self.account_combo)

        self.domain_combo = QtWidgets.QComboBox()
        self.domain_combo.setEditable(True)
        self.domain_combo.addItems(self.existing_domains)
        form.addRow("Домен / URL:", self.domain_combo)

        self.username_edit = QtWidgets.QLineEdit()
        form.addRow("Логин / Имя пользователя:", self.username_edit)

        # Пароль с кнопкой генерации
        password_layout = QtWidgets.QHBoxLayout()
        self.password_edit = QtWidgets.QLineEdit()
        self.password_edit.setEchoMode(QtWidgets.QLineEdit.Password)
        password_layout.addWidget(self.password_edit)

        self.generate_btn = QtWidgets.QPushButton("🎲")
        self.generate_btn.setToolTip("Сгенерировать пароль")
        self.generate_btn.setFixedWidth(40)
        self.generate_btn.clicked.connect(self.generate_password)
        password_layout.addWidget(self.generate_btn)

        form.addRow("Пароль:", password_layout)

        # Кнопка показать/скрыть пароль
        pw_btn = QtWidgets.QPushButton("Показать")
        pw_btn.setCheckable(True)

        def toggle_pw(checked):
            self.password_edit.setEchoMode(QtWidgets.QLineEdit.Normal if checked else QtWidgets.QLineEdit.Password)
            pw_btn.setText("Скрыть" if checked else "Показать")

        pw_btn.toggled.connect(toggle_pw)
        form.addRow("", pw_btn)

        self.tags_edit = QtWidgets.QLineEdit()
        self.tags_edit.setPlaceholderText("тег1, тег2")
        form.addRow("Теги (через запятую):", self.tags_edit)

        tag_h = QtWidgets.QHBoxLayout()
        self.tag_combo = QtWidgets.QComboBox()
        self.tag_combo.addItem("Добавить тег...")
        self.tag_combo.addItems(self.existing_tags)
        self.tag_combo.activated.connect(self._add_selected_tag)
        tag_h.addWidget(self.tag_combo)
        form.addRow("Быстрые теги:", tag_h)

        self.marker_combo = QtWidgets.QComboBox()
        for color_key, color_name in COLOR_MARKERS.items():
            self.marker_combo.addItem(color_name, color_key)
        form.addRow("Маркер:", self.marker_combo)

        self.notes_edit = QtWidgets.QPlainTextEdit()
        self.notes_edit.setMinimumHeight(120)
        form.addRow("Заметки:", self.notes_edit)

        layout.addLayout(form)

        # Кнопки
        btns = QtWidgets.QDialogButtonBox(
            QtWidgets.QDialogButtonBox.Ok | QtWidgets.QDialogButtonBox.Cancel
        )
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        layout.addWidget(btns)

    def generate_password(self):
        """Открыть генератор паролей"""
        dialog = PasswordGeneratorDialog(self)
        if dialog.exec() == QtWidgets.QDialog.Accepted:
            self.password_edit.setText(dialog.get_password())

    def _add_selected_tag(self, index):
        if index == 0:
            return

        tag = self.tag_combo.itemText(index)
        current = self.tags_edit.text().strip()
        tags = [t.strip() for t in current.split(',') if t.strip()]

        if tag not in tags:
            tags.append(tag)

        self.tags_edit.setText(', '.join(tags))

    def _populate_from_entry(self):
        """Заполнение полей из существующей записи"""
        self.account_combo.setCurrentText(self.entry.account_type or "")
        self.domain_combo.setCurrentText(self.entry.domain or "")
        self.username_edit.setText(self.entry.username or "")
        self.password_edit.setText(self.entry.password or "")
        self.tags_edit.setText(self.entry.tags or "")

        marker_color = self.entry.marker_color or ""
        index = self.marker_combo.findData(marker_color)
        if index >= 0:
            self.marker_combo.setCurrentIndex(index)

        self.notes_edit.setPlainText(self.entry.notes or "")

    def get_data(self) -> PasswordEntry:
        """Получение данных из формы"""
        return PasswordEntry(
            account_type=self.account_combo.currentText(),
            domain=self.domain_combo.currentText().strip(),
            username=self.username_edit.text(),
            password=self.password_edit.text(),
            tags=','.join([t.strip() for t in self.tags_edit.text().split(',') if t.strip()]),
            marker_color=self.marker_combo.currentData(),
            notes=self.notes_edit.toPlainText()
        )