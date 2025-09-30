"""Диалог генератора паролей"""

from PySide6 import QtWidgets, QtCore
from ...core.services.password_service import PasswordService
from .base_dialog import BaseDialog


class PasswordGeneratorDialog(BaseDialog):
    """Диалог генератора паролей"""

    def __init__(self, parent=None):
        super().__init__(parent, "Генератор паролей")
        self.setModal(True)
        self.resize(500, 400)
        self.generated_password = ""

        self.init_ui()
        self.apply_theme()
        self.generate_password()

    def init_ui(self):
        layout = QtWidgets.QVBoxLayout(self)

        # Настройки генерации
        settings_group = QtWidgets.QGroupBox("Настройки генерации")
        settings_layout = QtWidgets.QFormLayout(settings_group)

        # Длина пароля
        self.length_spin = QtWidgets.QSpinBox()
        self.length_spin.setRange(8, 64)
        self.length_spin.setValue(16)
        self.length_spin.valueChanged.connect(self.generate_password)
        settings_layout.addRow("Длина пароля:", self.length_spin)

        # Типы символов
        self.uppercase_cb = QtWidgets.QCheckBox("Заглавные буквы (A-Z)")
        self.uppercase_cb.setChecked(True)
        self.uppercase_cb.toggled.connect(self.generate_password)
        settings_layout.addRow("", self.uppercase_cb)

        self.lowercase_cb = QtWidgets.QCheckBox("Строчные буквы (a-z)")
        self.lowercase_cb.setChecked(True)
        self.lowercase_cb.toggled.connect(self.generate_password)
        settings_layout.addRow("", self.lowercase_cb)

        self.digits_cb = QtWidgets.QCheckBox("Цифры (0-9)")
        self.digits_cb.setChecked(True)
        self.digits_cb.toggled.connect(self.generate_password)
        settings_layout.addRow("", self.digits_cb)

        self.symbols_cb = QtWidgets.QCheckBox("Символы (!@#$%^&*...)")
        self.symbols_cb.setChecked(True)
        self.symbols_cb.toggled.connect(self.generate_password)
        settings_layout.addRow("", self.symbols_cb)

        layout.addWidget(settings_group)

        # Сгенерированный пароль
        password_group = QtWidgets.QGroupBox("Сгенерированный пароль")
        password_layout = QtWidgets.QVBoxLayout(password_group)

        self.password_edit = QtWidgets.QLineEdit()
        self.password_edit.setReadOnly(True)
        self.password_edit.setStyleSheet("""
            QLineEdit {
                font-family: 'Courier New';
                font-size: 14px;
                padding: 10px;
                background-color: #2d2d2d;
                color: white;
                border: 1px solid #444;
                border-radius: 4px;
            }
        """)
        password_layout.addWidget(self.password_edit)

        # Индикатор силы пароля
        self.strength_label = QtWidgets.QLabel("Сила пароля: ")
        self.strength_label.setStyleSheet("font-weight: bold;")
        password_layout.addWidget(self.strength_label)

        layout.addWidget(password_group)

        # Кнопки
        buttons_layout = QtWidgets.QHBoxLayout()

        self.generate_btn = QtWidgets.QPushButton("🔄 Сгенерировать новый")
        self.generate_btn.clicked.connect(self.generate_password)

        self.copy_btn = QtWidgets.QPushButton("📋 Копировать")
        self.copy_btn.clicked.connect(self.copy_password)

        self.use_btn = QtWidgets.QPushButton("✅ Использовать этот пароль")
        self.use_btn.clicked.connect(self.use_password)

        buttons_layout.addWidget(self.generate_btn)
        buttons_layout.addWidget(self.copy_btn)
        buttons_layout.addWidget(self.use_btn)

        layout.addLayout(buttons_layout)

    def generate_password(self):
        """Сгенерировать новый пароль"""
        length = self.length_spin.value()
        use_upper = self.uppercase_cb.isChecked()
        use_lower = self.lowercase_cb.isChecked()
        use_digits = self.digits_cb.isChecked()
        use_symbols = self.symbols_cb.isChecked()

        self.generated_password = PasswordService.generate_password(
            length, use_upper, use_lower, use_digits, use_symbols
        )

        self.password_edit.setText(self.generated_password)

        # Показать силу пароля
        strength_info = PasswordService.check_password_strength(self.generated_password)
        color = "#ff6b6b" if strength_info['strength'] == 'weak' else "#feca57" if strength_info[
                                                                                       'strength'] == 'medium' else "#51cf66"
        self.strength_label.setText(
            f"Сила пароля: <span style='color: {color}'>{strength_info['strength_text']}</span>")

    def copy_password(self):
        """Копировать пароль в буфер обмена"""
        if self.generated_password:
            QtWidgets.QApplication.clipboard().setText(self.generated_password)
            QtWidgets.QMessageBox.information(self, "Успех", "Пароль скопирован в буфер обмена!")

    def use_password(self):
        """Использовать этот пароль"""
        if self.generated_password:
            self.accept()

    def get_password(self) -> str:
        """Получить сгенерированный пароль"""
        return self.generated_password