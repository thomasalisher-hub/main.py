"""Диалог импорта данных из CSV"""

from PySide6 import QtWidgets, QtCore
from ...core.services.error_handler import ErrorHandler
from .base_dialog import BaseDialog


class ImportDialog(BaseDialog):
    """Диалог импорта данных из CSV файла"""

    def __init__(self, parent=None):
        super().__init__(parent, "Импорт данных из CSV")
        self.setModal(True)
        self.resize(500, 300)
        self.csv_path = ""
        self.imported_count = 0

        self.init_ui()
        self.apply_theme()

    def init_ui(self):
        layout = QtWidgets.QVBoxLayout(self)

        # Выбор файла
        file_group = QtWidgets.QGroupBox("Выбор CSV файла")
        file_layout = QtWidgets.QVBoxLayout(file_group)

        file_select_layout = QtWidgets.QHBoxLayout()
        self.file_path_edit = QtWidgets.QLineEdit()
        self.file_path_edit.setPlaceholderText("Выберите CSV файл для импорта...")
        self.file_path_edit.textChanged.connect(self.on_file_changed)
        file_select_layout.addWidget(self.file_path_edit)

        self.browse_btn = QtWidgets.QPushButton("Обзор...")
        self.browse_btn.clicked.connect(self.browse_file)
        file_select_layout.addWidget(self.browse_btn)

        file_layout.addLayout(file_select_layout)
        layout.addWidget(file_group)

        # Настройки импорта
        settings_group = QtWidgets.QGroupBox("Настройки импорта")
        settings_layout = QtWidgets.QVBoxLayout(settings_group)

        self.skip_duplicates_cb = QtWidgets.QCheckBox("Пропускать дубликаты (по логину и домену)")
        self.skip_duplicates_cb.setChecked(True)
        settings_layout.addWidget(self.skip_duplicates_cb)

        self.update_existing_cb = QtWidgets.QCheckBox("Обновлять существующие записи")
        self.update_existing_cb.setChecked(False)
        settings_layout.addWidget(self.update_existing_cb)

        layout.addWidget(settings_group)

        # Предпросмотр
        self.preview_group = QtWidgets.QGroupBox("Предпросмотр данных")
        self.preview_layout = QtWidgets.QVBoxLayout(self.preview_group)

        self.preview_table = QtWidgets.QTableWidget(0, 4)
        self.preview_table.setHorizontalHeaderLabels(["Тип", "Домен", "Логин", "Пароль"])
        self.preview_table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.preview_layout.addWidget(self.preview_table)

        layout.addWidget(self.preview_group)
        self.preview_group.setVisible(False)

        # Статус
        self.status_label = QtWidgets.QLabel("Выберите CSV файл для импорта")
        layout.addWidget(self.status_label)

        # Кнопки
        btn_layout = QtWidgets.QHBoxLayout()
        self.import_btn = QtWidgets.QPushButton("Импортировать")
        self.import_btn.setEnabled(False)
        self.import_btn.clicked.connect(self.accept)

        cancel_btn = QtWidgets.QPushButton("Отмена")
        cancel_btn.clicked.connect(self.reject)

        btn_layout.addWidget(self.import_btn)
        btn_layout.addStretch()
        btn_layout.addWidget(cancel_btn)

        layout.addLayout(btn_layout)

    def browse_file(self):
        """Выбор CSV файла"""
        from PySide6 import QtWidgets
        file_path, _ = QtWidgets.QFileDialog.getOpenFileName(
            self, "Выберите CSV файл", "", "CSV файлы (*.csv);;Все файлы (*)"
        )

        if file_path:
            self.file_path_edit.setText(file_path)
            self.csv_path = file_path
            self.load_preview(file_path)

    def on_file_changed(self, text):
        """Обработка изменения пути к файлу"""
        self.csv_path = text
        self.import_btn.setEnabled(bool(text))

    def load_preview(self, file_path):
        """Загрузка предпросмотра данных"""
        import csv
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                rows = list(reader)

                # Показываем первые 5 строк
                preview_rows = rows[:5]

                self.preview_table.setRowCount(len(preview_rows))

                for i, row in enumerate(preview_rows):
                    self.preview_table.setItem(i, 0, QtWidgets.QTableWidgetItem(row.get('account_type', '')))
                    self.preview_table.setItem(i, 1, QtWidgets.QTableWidgetItem(row.get('domain', '')))
                    self.preview_table.setItem(i, 2, QtWidgets.QTableWidgetItem(row.get('username', '')))

                    # Пароль показываем как звёздочки
                    password = row.get('password', '')
                    password_item = QtWidgets.QTableWidgetItem('*' * len(password) if password else '')
                    self.preview_table.setItem(i, 3, password_item)

                self.preview_group.setVisible(True)
                self.status_label.setText(f"Найдено записей: {len(rows)}. Показано первых 5.")

        except Exception as e:
            ErrorHandler.show_error(self, "Ошибка загрузки файла", str(e))
            self.preview_group.setVisible(False)

    def get_import_options(self) -> dict:
        """Получение настроек импорта"""
        return {
            'csv_path': self.csv_path,
            'skip_duplicates': self.skip_duplicates_cb.isChecked(),
            'update_existing': self.update_existing_cb.isChecked()
        }