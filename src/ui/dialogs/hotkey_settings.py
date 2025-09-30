"""Диалог настройки горячих клавиш"""

from PySide6 import QtWidgets, QtGui
from ...config.constants import DEFAULT_HOTKEYS
from .base_dialog import BaseDialog


class HotkeySettingsDialog(BaseDialog):
    """Диалог настройки горячих клавиш"""

    def __init__(self, parent=None, current_hotkeys: dict = None):
        super().__init__(parent, "Настройка горячих клавиш")
        self.setModal(True)
        self.resize(520, 500)

        self.current_hotkeys = current_hotkeys or DEFAULT_HOTKEYS.copy()
        self.new_hotkeys = self.current_hotkeys.copy()

        self.init_ui()
        self.apply_theme()

    def init_ui(self):
        layout = QtWidgets.QVBoxLayout(self)

        actions = [
            ("add_entry", "Добавить запись"),
            ("edit_entry", "Редактировать запись"),
            ("delete_entry", "Удалить запись"),
            ("clone_entry", "Клонировать запись"),
            ("clear_selection", "Снять выделение"),
            ("copy_password", "Копировать пароль"),
            ("toggle_passwords", "Показать/скрыть пароли"),
            ("export_csv", "Экспорт CSV"),
            ("focus_search", "Фокус на поиск"),
            ("select_all", "Выделить всё"),
            ("undo", "Отменить"),
            ("move_up", "Переместить вверх"),
            ("move_down", "Переместить вниз"),
            ("show_details", "Показать карточку записи"),
            ("change_password", "Сменить пароль БД"),
            ("rename_db", "Переименовать БД"),
            ("generate_password", "Генератор паролей"),
            ("show_dashboard", "Показать дашборд")
        ]

        self.table = QtWidgets.QTableWidget(len(actions), 2)
        self.table.setHorizontalHeaderLabels(["Действие", "Горячая клавиша"])
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.table.horizontalHeader().setSectionResizeMode(0, QtWidgets.QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(1, QtWidgets.QHeaderView.Fixed)
        self.table.setColumnWidth(1, 200)

        for row, (key, label) in enumerate(actions):
            item = QtWidgets.QTableWidgetItem(label)
            item.setFlags(item.flags() & ~QtCore.Qt.ItemIsEditable)
            self.table.setItem(row, 0, item)

            seq_edit = QtWidgets.QKeySequenceEdit(self)
            seq_edit.setKeySequence(QtGui.QKeySequence(self.current_hotkeys.get(key, "")))
            seq_edit.keySequenceChanged.connect(lambda seq, k=key: self._on_seq_changed(k, seq))
            self.table.setCellWidget(row, 1, seq_edit)

        layout.addWidget(self.table)

        btn_layout = QtWidgets.QHBoxLayout()
        btn_reset = QtWidgets.QPushButton("Сбросить к стандартным")
        btn_apply = QtWidgets.QPushButton("Применить")
        btn_cancel = QtWidgets.QPushButton("Отмена")

        btn_reset.clicked.connect(self.reset_to_default)
        btn_apply.clicked.connect(self.apply_changes)
        btn_cancel.clicked.connect(self.reject)

        btn_layout.addWidget(btn_reset)
        btn_layout.addStretch()
        btn_layout.addWidget(btn_apply)
        btn_layout.addWidget(btn_cancel)
        layout.addLayout(btn_layout)

    def _on_seq_changed(self, key, seq):
        ks = seq.toString()
        self.new_hotkeys[key] = ks

    def reset_to_default(self):
        """Сброс к стандартным настройкам"""
        self.new_hotkeys = DEFAULT_HOTKEYS.copy()
        for row in range(self.table.rowCount()):
            key = list(DEFAULT_HOTKEYS.keys())[row]
            widget = self.table.cellWidget(row, 1)
            if isinstance(widget, QtWidgets.QKeySequenceEdit):
                widget.setKeySequence(QtGui.QKeySequence(DEFAULT_HOTKEYS[key]))

    def apply_changes(self):
        """Применение изменений"""
        values = [v for v in self.new_hotkeys.values() if v]
        dupes = set([x for x in values if values.count(x) > 1])

        if dupes:
            QtWidgets.QMessageBox.warning(
                self,
                "Дубликаты",
                f"Обнаружены дублирующиеся горячие клавиши: {', '.join(sorted(dupes))}"
            )
            return

        self.accept()

    def get_hotkeys(self) -> dict:
        """Получение новых горячих клавиш"""
        return self.new_hotkeys