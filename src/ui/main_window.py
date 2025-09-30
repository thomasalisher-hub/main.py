"""Главное окно приложения"""

import os
import sys
from typing import Optional, List, Dict

from PySide6 import QtWidgets, QtCore, QtGui

from ..core.database.manager import DatabaseManager
from ..core.database.models import PasswordEntry
from ..core.services.password_service import PasswordService
from ..core.services.backup_service import BackupService
from ..core.services.config_service import ConfigService
from ..core.services.error_handler import ErrorHandler

from ..config.constants import DEFAULT_ACCOUNT_TYPES, DEFAULT_HOTKEYS

from .widgets.custom_header import CustomHeaderView
from .widgets.search_input import SearchLineEdit
from .widgets.database_status import DatabaseStatusWidget
from .widgets.hotkey_button import HotkeyButton
from .widgets.dashboard import DashboardWidget
from .widgets.entries_table import EntriesTableWidget

from .dialogs.add_edit_dialog import AddEditDialog
from .dialogs.password_generator import PasswordGeneratorDialog
from .dialogs.settings_dialog import SettingsDialog
from .dialogs.hotkey_settings import HotkeySettingsDialog
from .dialogs.detail_card import DetailCardDialog
from .dialogs.progress_dialog import ProgressDialog

from .utils.theme_manager import ThemeManager


class MainWindow(QtWidgets.QMainWindow):
    """Главное окно приложения"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("DarkShield Vault - Менеджер паролей")
        self.resize(1400, 800)

        # Инициализация сервисов
        self.config = ConfigService()
        self.settings = self.config.get_all_settings()
        self.password_service = PasswordService()

        # Состояние приложения
        self.dbm: Optional[DatabaseManager] = None
        self.db_password: Optional[str] = None
        self.show_passwords = False
        self.current_entries: List[PasswordEntry] = []
        self.last_entry_id: Optional[int] = None
        self.hotkeys = self.config.get_hotkeys()

        # Системный трей
        self.tray_icon: Optional[QtWidgets.QSystemTrayIcon] = None
        self.create_tray_icon()

        # Инициализация UI
        self.init_ui()
        self.apply_theme()
        self.setup_hotkeys()

    def init_ui(self):
        """Инициализация пользовательского интерфейса"""
        central_widget = QtWidgets.QWidget()
        self.setCentralWidget(central_widget)
        layout = QtWidgets.QVBoxLayout(central_widget)

        # Верхняя панель
        layout.addLayout(self.create_top_panel())

        # Вторичная панель
        layout.addLayout(self.create_secondary_panel())

        # Основной контент
        self.tab_widget = QtWidgets.QTabWidget()
        self.tab_widget.addTab(self.create_entries_tab(), "📋 Записи")
        self.tab_widget.addTab(self.create_dashboard_tab(), "📊 Дашборд")
        layout.addWidget(self.tab_widget)

        # Статус бар
        self.setStatusBar(QtWidgets.QStatusBar())

    def create_top_panel(self) -> QtWidgets.QHBoxLayout:
        """Создание верхней панели"""
        top_panel = QtWidgets.QHBoxLayout()

        # Заголовок
        title_label = QtWidgets.QLabel("DarkShield Vault")
        title_label.setStyleSheet("""
            QLabel {
                font-size: 18px;
                font-weight: bold;
                color: #ffffff;
                padding: 8px 0px;
            }
        """)
        top_panel.addWidget(title_label)

        top_panel.addStretch()

        # Кнопки управления БД
        db_buttons_layout = QtWidgets.QHBoxLayout()
        self.btn_new = QtWidgets.QPushButton("🗃️ Создать БД")
        self.btn_open = QtWidgets.QPushButton("📂 Открыть БД")
        self.btn_close = QtWidgets.QPushButton("🔒 Закрыть БД")

        self.btn_new.clicked.connect(self.create_db)
        self.btn_open.clicked.connect(self.open_db)
        self.btn_close.clicked.connect(self.close_db)

        db_buttons_layout.addWidget(self.btn_new)
        db_buttons_layout.addWidget(self.btn_open)
        db_buttons_layout.addWidget(self.btn_close)
        top_panel.addLayout(db_buttons_layout)

        # Статус БД
        self.db_status = DatabaseStatusWidget()
        top_panel.addWidget(self.db_status)

        return top_panel

    def create_secondary_panel(self) -> QtWidgets.QHBoxLayout:
        """Создание вторичной панели"""
        secondary_panel = QtWidgets.QHBoxLayout()

        self.btn_change_password = HotkeyButton("🔑 Сменить пароль", self.hotkeys.get("change_password", ""))
        self.btn_rename_db = HotkeyButton("✏️ Переименовать БД", self.hotkeys.get("rename_db", ""))
        self.btn_minimize = HotkeyButton("📋 Свернуть в трей", "")
        self.btn_hotkeys = HotkeyButton("⌨️ Горячие клавиши", "")
        self.btn_settings = HotkeyButton("⚙️ Настройки", "")
        self.btn_generate_pw = HotkeyButton("🎲 Генератор", self.hotkeys.get("generate_password", ""))
        self.btn_import = HotkeyButton("📥 Импорт CSV", "")
        self.btn_stats = HotkeyButton("📈 Статистика", "")

        self.btn_change_password.clicked.connect(self.change_db_password)
        self.btn_rename_db.clicked.connect(self.rename_db)
        self.btn_minimize.clicked.connect(self.hide_to_tray)
        self.btn_hotkeys.clicked.connect(self.show_hotkey_settings)
        self.btn_settings.clicked.connect(self.show_settings)
        self.btn_generate_pw.clicked.connect(self.show_password_generator)
        self.btn_import.clicked.connect(self.import_from_csv)
        self.btn_stats.clicked.connect(self.show_advanced_statistics)

        secondary_panel.addWidget(self.btn_change_password)
        secondary_panel.addWidget(self.btn_rename_db)
        secondary_panel.addWidget(self.btn_minimize)
        secondary_panel.addWidget(self.btn_hotkeys)
        secondary_panel.addWidget(self.btn_settings)
        secondary_panel.addWidget(self.btn_generate_pw)
        secondary_panel.addStretch()
        secondary_panel.addWidget(self.btn_import)
        secondary_panel.addWidget(self.btn_stats)

        return secondary_panel

    def create_entries_tab(self) -> QtWidgets.QWidget:
        """Создание вкладки с записями"""
        tab = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(tab)

        # Панель фильтров и поиска
        layout.addLayout(self.create_filters_panel())

        # Таблица записей
        self.entries_table = EntriesTableWidget()
        self.entries_table.itemSelectionChanged.connect(self.on_selection_changed)
        self.entries_table.doubleClicked.connect(self.show_details)
        self.entries_table.setContextMenuPolicy(QtCore.Qt.CustomContextMenu)
        self.entries_table.customContextMenuRequested.connect(self.show_context_menu)
        layout.addWidget(self.entries_table)

        # Панель действий
        layout.addLayout(self.create_actions_panel())

        return tab

    def create_filters_panel(self) -> QtWidgets.QHBoxLayout:
        """Создание панели фильтров"""
        filters_panel = QtWidgets.QHBoxLayout()

        # Фильтр по типу аккаунта
        self.account_filter = QtWidgets.QComboBox()
        self.account_filter.addItem("Все")
        self.account_filter.addItems(DEFAULT_ACCOUNT_TYPES)
        self.account_filter.currentIndexChanged.connect(self.refresh_entries)
        filters_panel.addWidget(QtWidgets.QLabel("Тип:"))
        filters_panel.addWidget(self.account_filter)

        # Фильтр по домену
        self.domain_filter = QtWidgets.QComboBox()
        self.domain_filter.setEditable(True)
        self.domain_filter.setInsertPolicy(QtWidgets.QComboBox.NoInsert)
        self.domain_filter.currentTextChanged.connect(self.refresh_entries)
        filters_panel.addWidget(QtWidgets.QLabel("Домен:"))
        filters_panel.addWidget(self.domain_filter)

        # Фильтр по тегам
        self.tag_filter = QtWidgets.QComboBox()
        self.tag_filter.setEditable(True)
        self.tag_filter.setInsertPolicy(QtWidgets.QComboBox.NoInsert)
        self.tag_filter.currentTextChanged.connect(self.refresh_entries)
        filters_panel.addWidget(QtWidgets.QLabel("Тег:"))
        filters_panel.addWidget(self.tag_filter)

        # Поиск
        self.search_edit = SearchLineEdit()
        self.search_edit.textChanged.connect(self.refresh_entries)
        filters_panel.addWidget(QtWidgets.QLabel("Поиск:"))
        filters_panel.addWidget(self.search_edit)

        return filters_panel

    def create_actions_panel(self) -> QtWidgets.QHBoxLayout:
        """Создание панели действий"""
        actions_panel = QtWidgets.QHBoxLayout()

        self.btn_add = HotkeyButton("➕ Добавить", self.hotkeys.get("add_entry", ""))
        self.btn_edit = HotkeyButton("✏️ Редактировать", self.hotkeys.get("edit_entry", ""))
        self.btn_delete = HotkeyButton("🗑️ Удалить", self.hotkeys.get("delete_entry", ""))
        self.btn_clone = HotkeyButton("⎘ Клонировать", self.hotkeys.get("clone_entry", ""))
        self.btn_clear_selection = HotkeyButton("❌ Снять выделение", self.hotkeys.get("clear_selection", ""))
        self.btn_copy_pw = HotkeyButton("📋 Копировать пароль", self.hotkeys.get("copy_password", ""))
        self.btn_toggle_pw = HotkeyButton("👁️ Показать пароли", self.hotkeys.get("toggle_passwords", ""))
        self.btn_export = HotkeyButton("📤 Экспорт CSV", self.hotkeys.get("export_csv", ""))
        self.btn_show_details = HotkeyButton("📋 Карточка", self.hotkeys.get("show_details", ""))

        self.btn_toggle_pw.setCheckable(True)
        self.btn_toggle_pw.toggled.connect(self.toggle_passwords_visibility)

        self.btn_add.clicked.connect(self.add_entry)
        self.btn_edit.clicked.connect(self.edit_entry)
        self.btn_delete.clicked.connect(self.delete_entry)
        self.btn_clone.clicked.connect(self.clone_entry)
        self.btn_clear_selection.clicked.connect(self.clear_selection)
        self.btn_export.clicked.connect(self.export_csv)
        self.btn_copy_pw.clicked.connect(self.copy_password)
        self.btn_show_details.clicked.connect(self.show_details)

        actions_panel.addWidget(self.btn_add)
        actions_panel.addWidget(self.btn_edit)
        actions_panel.addWidget(self.btn_delete)
        actions_panel.addWidget(self.btn_clone)
        actions_panel.addWidget(self.btn_clear_selection)
        actions_panel.addWidget(self.btn_copy_pw)
        actions_panel.addWidget(self.btn_toggle_pw)
        actions_panel.addWidget(self.btn_show_details)
        actions_panel.addStretch()
        actions_panel.addWidget(self.btn_export)

        return actions_panel

    def create_dashboard_tab(self) -> QtWidgets.QWidget:
        """Создание вкладки дашборда"""
        tab = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(tab)

        self.dashboard = DashboardWidget(self)
        layout.addWidget(self.dashboard)

        return tab

    def apply_theme(self):
        """Применение текущей темы"""
        ThemeManager.apply_theme(self, self.settings.get('theme', 'dark'))

    def setup_hotkeys(self):
        """Настройка горячих клавиш"""
        self._hotkey_shortcuts = []

        shortcuts = [
            (self.hotkeys.get("focus_search"), self.focus_search),
            (self.hotkeys.get("select_all"), self.select_all),
            (self.hotkeys.get("clear_selection"), self.clear_selection),
            (self.hotkeys.get("add_entry"), self.add_entry),
            (self.hotkeys.get("edit_entry"), self.edit_entry),
            (self.hotkeys.get("delete_entry"), self.delete_entry),
            (self.hotkeys.get("clone_entry"), self.clone_entry),
            (self.hotkeys.get("copy_password"), self.copy_password),
            (self.hotkeys.get("toggle_passwords"), lambda: self.btn_toggle_pw.click()),
            (self.hotkeys.get("export_csv"), self.export_csv),
            (self.hotkeys.get("show_details"), self.show_details),
            (self.hotkeys.get("generate_password"), self.show_password_generator),
            (self.hotkeys.get("show_dashboard"), self.show_dashboard)
        ]

        for key_sequence, callback in shortcuts:
            if key_sequence:
                try:
                    shortcut = QtGui.QShortcut(QtGui.QKeySequence(key_sequence), self)
                    shortcut.activated.connect(callback)
                    self._hotkey_shortcuts.append(shortcut)
                except Exception:
                    pass

    # Методы работы с БД
    def create_db(self):
        """Создание новой базы данных"""
        last_dir = self.config.get("last_directory", os.path.expanduser("~"))
        path, _ = QtWidgets.QFileDialog.getSaveFileName(
            self, "Создать файл базы данных", last_dir, "SQLite БД (*.db);;Все файлы (*)"
        )

        if not path:
            return

        self.config.set("last_directory", os.path.dirname(path))

        password, ok = QtWidgets.QInputDialog.getText(
            self, "Установить пароль БД", "Введите новый пароль:", QtWidgets.QLineEdit.Password
        )

        if not ok or not password:
            return

        try:
            if self.dbm:
                self.dbm.close()

            self.dbm = DatabaseManager(path)
            self.dbm.create_new_db(password)
            self.db_password = password

            self.db_status.set_connected(True, os.path.basename(path))
            self.statusBar().showMessage("База данных создана и открыта.", 5000)
            self.refresh_entries()

        except Exception as e:
            ErrorHandler.show_error(self, "Ошибка создания БД", str(e))
            self.dbm = None
            self.db_password = None

    def open_db(self):
        """Открытие существующей базы данных"""
        last_dir = self.config.get("last_directory", os.path.expanduser("~"))
        path, _ = QtWidgets.QFileDialog.getOpenFileName(
            self, "Открыть файл базы данных", last_dir, "SQLite БД (*.db);;Все файлы (*)"
        )

        if not path:
            return

        self.config.set("last_directory", os.path.dirname(path))

        password, ok = QtWidgets.QInputDialog.getText(
            self, "Пароль БД", "Введите пароль БД:", QtWidgets.QLineEdit.Password
        )

        if not ok:
            return

        try:
            if self.dbm:
                self.dbm.close()

            self.dbm = DatabaseManager(path)
            if self.dbm.open_existing_db(password):
                self.db_password = password
                self.db_status.set_connected(True, os.path.basename(path))
                self.statusBar().showMessage("База данных открыта.", 5000)
                self.refresh_entries()
            else:
                ErrorHandler.show_error(self, "Ошибка аутентификации", "Неправильный пароль.")

        except Exception as e:
            ErrorHandler.show_error(self, "Ошибка открытия БД", str(e))
            self.dbm = None
            self.db_password = None

    def close_db(self):
        """Закрытие базы данных"""
        if self.dbm:
            # Предложить создать бэкап
            if self.settings.get('backup_on_close', True):
                reply = QtWidgets.QMessageBox.question(
                    self,
                    "Резервная копия",
                    "Хотите создать резервную копию базы данных перед закрытием?",
                    QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No | QtWidgets.QMessageBox.Cancel
                )

                if reply == QtWidgets.QMessageBox.Yes:
                    try:
                        backup_path = BackupService.create_backup(self.dbm.db_path)
                        QtWidgets.QMessageBox.information(
                            self,
                            "Резервная копия создана",
                            f"Резервная копия сохранена в:\n{backup_path}"
                        )
                    except Exception as e:
                        ErrorHandler.show_error(self, "Ошибка создания резервной копии", str(e))
                elif reply == QtWidgets.QMessageBox.Cancel:
                    return

            self.dbm.close()
            self.dbm = None
            self.db_password = None
            self.db_status.set_connected(False)
            self.entries_table.setRowCount(0)
            self.current_entries = []
            self.statusBar().showMessage("База данных закрыта.", 3000)

    def refresh_entries(self):
        """Обновление списка записей"""
        if not self.dbm:
            self.entries_table.setRowCount(0)
            self.current_entries = []
            return

        try:
            filters = {}

            # Применяем фильтры
            account_type = self.account_filter.currentText()
            if account_type != "Все":
                filters['account_type'] = account_type

            domain = self.domain_filter.currentText().strip()
            if domain:
                filters['domain'] = domain

            tag = self.tag_filter.currentText().strip()
            if tag:
                filters['tags'] = tag

            search_text = self.search_edit.text().strip() or None

            self.current_entries = self.dbm.list_entries(filters=filters, search_text=search_text)
            self.entries_table.update_entries(self.current_entries, self.show_passwords)

            # Обновляем фильтры
            self.update_filters()

            # Обновляем дашборд
            self.dashboard.refresh_stats()

        except Exception as e:
            ErrorHandler.show_error(self, "Ошибка чтения записей", str(e))

    def update_filters(self):
        """Обновление списков фильтров"""
        if not self.dbm:
            return

        try:
            # Получаем уникальные теги и домены
            all_entries = self.dbm.list_entries()
            tags_set = set()
            domains_set = set()

            for entry in all_entries:
                if entry.tags:
                    for tag in entry.tags.split(','):
                        tags_set.add(tag.strip())
                if entry.domain:
                    domains_set.add(entry.domain)

            # Обновляем комбобоксы
            current_domain = self.domain_filter.currentText()
            current_tag = self.tag_filter.currentText()

            self.domain_filter.clear()
            self.domain_filter.addItem("")
            self.domain_filter.addItems(sorted(domains_set))

            self.tag_filter.clear()
            self.tag_filter.addItem("")
            self.tag_filter.addItems(sorted(tags_set))

            # Восстанавливаем выбранные значения
            if current_domain in domains_set:
                self.domain_filter.setCurrentText(current_domain)
            if current_tag in tags_set:
                self.tag_filter.setCurrentText(current_tag)

        except Exception as e:
            print(f"Ошибка обновления фильтров: {e}")

    # Методы работы с записями
    def add_entry(self):
        """Добавление новой записи"""
        if not self.dbm:
            ErrorHandler.show_warning(self, "Сначала откройте или создайте базу данных.")
            return

        # Получаем существующие теги и домены для автодополнения
        existing_tags = []
        existing_domains = []
        try:
            all_entries = self.dbm.list_entries()
            for entry in all_entries:
                if entry.tags:
                    existing_tags.extend([tag.strip() for tag in entry.tags.split(',')])
                if entry.domain:
                    existing_domains.append(entry.domain)
        except:
            pass

        dialog = AddEditDialog(
            self,
            account_types=DEFAULT_ACCOUNT_TYPES,
            existing_tags=sorted(set(existing_tags)),
            existing_domains=sorted(set(existing_domains))
        )

        if dialog.exec() == QtWidgets.QDialog.Accepted:
            try:
                new_entry = dialog.get_data()
                new_id = self.dbm.add_entry(new_entry)
                self.last_entry_id = new_id
                self.statusBar().showMessage("Запись добавлена.", 3000)
                self.refresh_entries()
            except Exception as e:
                ErrorHandler.show_error(self, "Ошибка добавления записи", str(e))

    def edit_entry(self):
        """Редактирование выбранной записи"""
        entry = self.get_selected_entry()
        if not entry:
            ErrorHandler.show_info(self, "Выберите запись для редактирования.")
            return

        # Получаем существующие теги и домены для автодополнения
        existing_tags = []
        existing_domains = []
        try:
            all_entries = self.dbm.list_entries()
            for e in all_entries:
                if e.tags:
                    existing_tags.extend([tag.strip() for tag in e.tags.split(',')])
                if e.domain:
                    existing_domains.append(e.domain)
        except:
            pass

        dialog = AddEditDialog(
            self,
            entry=entry,
            account_types=DEFAULT_ACCOUNT_TYPES,
            existing_tags=sorted(set(existing_tags)),
            existing_domains=sorted(set(existing_domains))
        )

        if dialog.exec() == QtWidgets.QDialog.Accepted:
            try:
                updated_entry = dialog.get_data()
                updated_entry.id = entry.id  # Сохраняем ID
                self.dbm.update_entry(updated_entry)
                self.statusBar().showMessage("Запись обновлена.", 3000)
                self.refresh_entries()
            except Exception as e:
                ErrorHandler.show_error(self, "Ошибка обновления записи", str(e))

    def delete_entry(self):
        """Удаление выбранной записи"""
        entry = self.get_selected_entry()
        if not entry:
            ErrorHandler.show_info(self, "Выберите запись для удаления.")
            return

        reply = QtWidgets.QMessageBox.question(
            self,
            "Подтверждение удаления",
            f"Удалить запись '{entry.account_type} - {entry.domain}'?",
            QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No
        )

        if reply == QtWidgets.QMessageBox.Yes:
            try:
                self.dbm.delete_entry(entry.id)
                self.statusBar().showMessage("Запись удалена.", 3000)
                self.refresh_entries()
            except Exception as e:
                ErrorHandler.show_error(self, "Ошибка удаления записи", str(e))

    def clone_entry(self):
        """Клонирование выбранной записи"""
        entry = self.get_selected_entry()
        if not entry:
            ErrorHandler.show_info(self, "Выберите запись для клонирования.")
            return

        # Создаем копию записи
        cloned_entry = PasswordEntry(
            account_type=entry.account_type,
            domain=entry.domain,
            username=entry.username,
            password=entry.password,
            tags=entry.tags,
            marker_color=entry.marker_color,
            notes=entry.notes
        )

        try:
            new_id = self.dbm.add_entry(cloned_entry)
            self.last_entry_id = new_id
            self.statusBar().showMessage("Запись склонирована.", 3000)
            self.refresh_entries()
        except Exception as e:
            ErrorHandler.show_error(self, "Ошибка клонирования записи", str(e))

    def copy_password(self):
        """Копирование пароля в буфер обмена"""
        entry = self.get_selected_entry()
        if not entry:
            return

        if entry.password:
            QtWidgets.QApplication.clipboard().setText(entry.password)
            self.statusBar().showMessage("Пароль скопирован в буфер обмена.", 3000)
        else:
            ErrorHandler.show_info(self, "У выбранной записи нет пароля.")

    def show_details(self):
        """Показать детальную информацию о записи"""
        entry = self.get_selected_entry()
        if not entry:
            ErrorHandler.show_info(self, "Выберите запись для просмотра.")
            return

        dialog = DetailCardDialog(self, entry)
        result = dialog.exec()

        if result == 2:  # Код для редактирования
            self.edit_entry()

    def export_csv(self):
        """Экспорт данных в CSV"""
        if not self.dbm:
            ErrorHandler.show_warning(self, "Сначала откройте базу данных.")
            return

        last_dir = self.config.get("last_directory", os.path.expanduser("~"))
        path, _ = QtWidgets.QFileDialog.getSaveFileName(
            self, "Экспорт в CSV", last_dir, "CSV файлы (*.csv);;Все файлы (*)"
        )

        if not path:
            return

        self.config.set("last_directory", os.path.dirname(path))

        try:
            self.dbm.export_csv(path)
            QtWidgets.QMessageBox.information(self, "Экспортировано", f"Данные экспортированы в:\n{path}")
        except Exception as e:
            ErrorHandler.show_error(self, "Ошибка экспорта", str(e))

    # Вспомогательные методы
    def get_selected_entry(self) -> Optional[PasswordEntry]:
        """Получение выбранной записи"""
        entry_id = self.entries_table.get_selected_entry_id()
        if entry_id == -1:
            return None

        return next((entry for entry in self.current_entries if entry.id == entry_id), None)

    def toggle_passwords_visibility(self, checked: bool):
        """Переключение видимости паролей"""
        self.show_passwords = checked
        self.btn_toggle_pw.setText("👁️ Скрыть пароли" if checked else "👁️ Показать пароли")
        self.entries_table.update_entries(self.current_entries, self.show_passwords)

    def clear_selection(self):
        """Очистка выделения"""
        self.entries_table.clearSelection()

    def select_all(self):
        """Выделение всех записей"""
        self.entries_table.selectAll()

    def focus_search(self):
        """Фокусировка на поле поиска"""
        self.search_edit.setFocus()
        self.search_edit.selectAll()

    def show_dashboard(self):
        """Показать дашборд"""
        self.tab_widget.setCurrentIndex(1)
        self.dashboard.refresh_stats()

    # Диалоги
    def show_password_generator(self):
        """Показать генератор паролей"""
        dialog = PasswordGeneratorDialog(self)
        dialog.exec()

    def show_settings(self):
        """Показать настройки"""
        dialog = SettingsDialog(self, self.settings)
        if dialog.exec() == QtWidgets.QDialog.Accepted:
            new_settings = dialog.get_settings()
            self.config.update_settings(new_settings)
            self.settings = new_settings
            self.apply_theme()
            ErrorHandler.show_info(self, "Настройки сохранены!")

    def show_hotkey_settings(self):
        """Показать настройки горячих клавиш"""
        dialog = HotkeySettingsDialog(self, self.hotkeys)
        if dialog.exec() == QtWidgets.QDialog.Accepted:
            self.hotkeys = dialog.get_hotkeys()
            self.config.save_hotkeys(self.hotkeys)
            self.setup_hotkeys()
            ErrorHandler.show_info(self, "Горячие клавиши обновлены!")

    def change_db_password(self):
        """Смена пароля базы данных"""
        if not self.dbm:
            ErrorHandler.show_warning(self, "Сначала откройте базу данных.")
            return

        # Реализация смены пароля...
        pass

    def rename_db(self):
        """Переименование базы данных"""
        if not self.dbm:
            ErrorHandler.show_warning(self, "Сначала откройте базу данных.")
            return

        # Реализация переименования...
        pass

    # Контекстное меню
    def show_context_menu(self, position):
        """Показать контекстное меню"""
        menu = QtWidgets.QMenu(self)

        entry = self.get_selected_entry()
        if entry:
            menu.addAction("✏️ Редактировать", self.edit_entry)
            menu.addAction("⎘ Клонировать", self.clone_entry)
            menu.addAction("🗑️ Удалить", self.delete_entry)
            menu.addSeparator()
            menu.addAction("📋 Копировать пароль", self.copy_password)
            menu.addAction("📋 Копировать логин", self.copy_username)
            menu.addAction("🌐 Открыть сайт", self.open_website)
            menu.addAction("📋 Показать карточку", self.show_details)
        else:
            menu.addAction("➕ Создать запись", self.add_entry)

        menu.exec(self.entries_table.mapToGlobal(position))

    def copy_username(self):
        """Копирование логина в буфер обмена"""
        entry = self.get_selected_entry()
        if entry and entry.username:
            QtWidgets.QApplication.clipboard().setText(entry.username)
            self.statusBar().showMessage("Логин скопирован", 3000)

    def open_website(self):
        """Открытие веб-сайта"""
        entry = self.get_selected_entry()
        if entry and entry.domain:
            domain = entry.domain
            if not domain.startswith(('http://', 'https://')):
                domain = 'https://' + domain
            QtGui.QDesktopServices.openUrl(QtCore.QUrl(domain))

    def on_selection_changed(self):
        """Обработка изменения выделения"""
        has_selection = self.entries_table.get_selected_entry_id() != -1
        self.btn_edit.setEnabled(has_selection)
        self.btn_delete.setEnabled(has_selection)
        self.btn_clone.setEnabled(has_selection)
        self.btn_copy_pw.setEnabled(has_selection)
        self.btn_show_details.setEnabled(has_selection)

    # Системный трей
    def create_tray_icon(self):
        """Создание иконки в системном трее"""
        if QtWidgets.QSystemTrayIcon.isSystemTrayAvailable():
            self.tray_icon = QtWidgets.QSystemTrayIcon(self)
            pixmap = QtGui.QPixmap(16, 16)
            pixmap.fill(QtGui.QColor(80, 80, 160))
            self.tray_icon.setIcon(QtGui.QIcon(pixmap))
            self.tray_icon.setToolTip("DarkShield Vault")

            tray_menu = QtWidgets.QMenu()
            show_action = tray_menu.addAction("Показать")
            quit_action = tray_menu.addAction("Выход")

            show_action.triggered.connect(self.show_from_tray)
            quit_action.triggered.connect(QtWidgets.QApplication.quit)

            self.tray_icon.setContextMenu(tray_menu)
            self.tray_icon.activated.connect(self.tray_icon_activated)

    def tray_icon_activated(self, reason):
        """Обработка активации иконки в трее"""
        if reason == QtWidgets.QSystemTrayIcon.DoubleClick:
            self.show_from_tray()

    def hide_to_tray(self):
        """Скрытие в системный трей"""
        if self.tray_icon:
            self.hide()
            self.tray_icon.show()

    def show_from_tray(self):
        """Показать из системного трея"""
        if self.tray_icon:
            self.tray_icon.hide()
        self.show()
        self.raise_()
        self.activateWindow()

    def closeEvent(self, event):
        """Обработка закрытия приложения"""
        # Предложить создать бэкап при закрытии БД
        if self.dbm and self.settings.get('backup_on_close', True):
            reply = QtWidgets.QMessageBox.question(
                self,
                "Резервная копия",
                "Хотите создать резервную копию базы данных перед закрытием?",
                QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No | QtWidgets.QMessageBox.Cancel
            )

            if reply == QtWidgets.QMessageBox.Yes:
                try:
                    backup_path = BackupService.create_backup(self.dbm.db_path)
                    QtWidgets.QMessageBox.information(
                        self,
                        "Резервная копия создана",
                        f"Резервная копия сохранена в:\n{backup_path}"
                    )
                except Exception as e:
                    ErrorHandler.show_error(self, "Ошибка создания резервной копии", str(e))
            elif reply == QtWidgets.QMessageBox.Cancel:
                event.ignore()
                return

        # Сворачивание в трей или закрытие
        if self.tray_icon and self.tray_icon.isVisible():
            event.ignore()
            self.hide()
            self.tray_icon.showMessage(
                "DarkShield Vault",
                "Приложение свернуто в трей. Для выхода используйте правый клик по иконке.",
                QtWidgets.QSystemTrayIcon.Information,
                2000
            )
        else:
            # Сохраняем настройки
            self.config.save_hotkeys(self.hotkeys)
            if self.tray_icon:
                self.tray_icon.hide()
            event.accept()

    def change_db_password(self):
        """Смена пароля базы данных"""
        if not self.dbm:
            ErrorHandler.show_warning(self, "Сначала откройте базу данных.")
            return

        # Запрос старого пароля
        old_password, ok = QtWidgets.QInputDialog.getText(
            self, "Смена пароля", "Введите текущий пароль:",
            QtWidgets.QLineEdit.Password
        )
        if not ok:
            return

        # Запрос нового пароля
        new_password, ok = QtWidgets.QInputDialog.getText(
            self, "Смена пароля", "Введите новый пароль:",
            QtWidgets.QLineEdit.Password
        )
        if not ok or not new_password:
            return

        # Подтверждение пароля
        confirm_password, ok = QtWidgets.QInputDialog.getText(
            self, "Смена пароля", "Подтвердите новый пароль:",
            QtWidgets.QLineEdit.Password
        )
        if not ok:
            return

        if new_password != confirm_password:
            ErrorHandler.show_error(self, "Ошибка", "Пароли не совпадают.")
            return

        try:
            # Показываем диалог прогресса
            progress = ProgressDialog("Смена пароля базы данных...", self)
            progress.show()

            # Выполняем смену пароля
            self.dbm.change_password(old_password, new_password)
            self.db_password = new_password

            progress.close()
            ErrorHandler.show_info(self, "Пароль успешно изменен!")
            self.statusBar().showMessage("Пароль БД изменен", 3000)

        except Exception as e:
            if 'progress' in locals():
                progress.close()
            ErrorHandler.show_error(self, "Ошибка смены пароля", str(e))

    def rename_db(self):
        """Переименование базы данных"""
        if not self.dbm:
            ErrorHandler.show_warning(self, "Сначала откройте базу данных.")
            return

        current_path = self.dbm.db_path
        current_name = os.path.basename(current_path)

        new_name, ok = QtWidgets.QInputDialog.getText(
            self, "Переименование БД",
            "Введите новое имя для базы данных:",
            text=current_name
        )
        if not ok or not new_name:
            return

        if new_name == current_name:
            return

        new_path = os.path.join(os.path.dirname(current_path), new_name)

        if os.path.exists(new_path):
            ErrorHandler.show_error(self, "Ошибка", "Файл с таким именем уже существует.")
            return

        try:
            # Закрываем БД
            self.dbm.close()

            # Переименовываем файл
            os.rename(current_path, new_path)

            # Открываем заново
            self.dbm = DatabaseManager(new_path)
            self.dbm.open_existing_db(self.db_password)

            # Обновляем интерфейс
            self.db_status.set_connected(True, new_name)
            self.statusBar().showMessage("База данных переименована", 3000)
            self.refresh_entries()

        except Exception as e:
            ErrorHandler.show_error(self, "Ошибка переименования БД", str(e))

            # Пытаемся восстановить соединение
            try:
                if os.path.exists(current_path):
                    self.dbm = DatabaseManager(current_path)
                    self.dbm.open_existing_db(self.db_password)
                    self.refresh_entries()
            except:
                self.dbm = None
                self.db_password = None
                self.db_status.set_connected(False)

    def import_from_csv(self):
        """Импорт данных из CSV"""
        if not self.dbm:
            ErrorHandler.show_warning(self, "Сначала откройте базу данных.")
            return

        from .dialogs.import_dialog import ImportDialog
        dialog = ImportDialog(self)

        if dialog.exec() == QtWidgets.QDialog.Accepted:
            options = dialog.get_import_options()

            try:
                progress = ProgressDialog("Импорт данных из CSV...", self)
                progress.show()

                imported_count = self.dbm.import_from_csv(options['csv_path'])

                progress.close()

                if imported_count > 0:
                    self.statusBar().showMessage(f"Импортировано записей: {imported_count}", 5000)
                    self.refresh_entries()
                    ErrorHandler.show_info(self, f"Успешно импортировано {imported_count} записей!")
                else:
                    ErrorHandler.show_warning(self, "Не удалось импортировать ни одной записи.")

            except Exception as e:
                if 'progress' in locals():
                    progress.close()
                ErrorHandler.show_error(self, "Ошибка импорта", str(e))

    def show_advanced_statistics(self):
        """Показать расширенную статистику"""
        if not self.dbm:
            ErrorHandler.show_warning(self, "Сначала откройте базу данных.")
            return

        try:
            stats = self.dbm.get_statistics()

            stats_text = f"""
    📊 Расширенная статистика:

    • Всего записей: {stats['total_entries']}
    • Уникальных доменов: {stats['domains_count']}
    • Уникальных тегов: {stats['tags_count']}
    • Последнее обновление: {format_date(stats['last_update'])}

    📈 Распределение по типам:
    """
            for acc_type, count in stats['type_stats'].items():
                stats_text += f"   {acc_type}: {count} записей\n"

            stats_text += "\n🎯 Маркеры:"
            for marker, count in stats['marker_stats'].items():
                marker_name = marker if marker else "Без маркера"
                stats_text += f"   {marker_name}: {count} записей\n"

            QtWidgets.QMessageBox.information(self, "Расширенная статистика", stats_text.strip())

        except Exception as e:
            ErrorHandler.show_error(self, "Ошибка загрузки статистики", str(e))