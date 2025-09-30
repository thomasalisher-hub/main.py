"""Диалог карточки записи"""

from PySide6 import QtWidgets, QtCore
from ...core.database.models import PasswordEntry
from ...config.constants import MARKER_EMOJIS, MARKER_TOOLTIPS
from ..utils.ui_helpers import format_date
from .base_dialog import BaseDialog


class DetailCardDialog(BaseDialog):
    """Диалог с детальной информацией о записи"""

    def __init__(self, parent=None, entry: PasswordEntry = None):
        super().__init__(parent, "Информация о записи")
        self.setModal(True)
        self.entry = entry or PasswordEntry()
        self.setFixedWidth(480)

        self.init_ui()
        self.apply_theme()

    def init_ui(self):
        layout = QtWidgets.QVBoxLayout(self)

        title = QtWidgets.QLabel(self.entry.account_type or "Без типа")
        title.setFont(QtGui.QFont("Arial", 16, QtGui.QFont.Bold))
        title.setTextInteractionFlags(QtCore.Qt.TextSelectableByMouse)
        layout.addWidget(title)

        header_row = QtWidgets.QHBoxLayout()

        id_lbl = QtWidgets.QLabel(f"ID: {self.entry.id or ''}")
        id_lbl.setStyleSheet("color:#bbb; font-weight: bold;")
        id_lbl.setTextInteractionFlags(QtCore.Qt.TextSelectableByMouse)
        header_row.addWidget(id_lbl)

        marker = MARKER_EMOJIS.get(self.entry.marker_color or '', "⚪")
        marker_lbl = QtWidgets.QLabel(marker)
        marker_lbl.setFixedWidth(30)
        marker_lbl.setAlignment(QtCore.Qt.AlignCenter)
        marker_lbl.setToolTip(MARKER_TOOLTIPS.get(self.entry.marker_color or '', "Без маркера"))
        header_row.addWidget(marker_lbl)

        tags = self.entry.tags or ''
        if tags:
            tags_lbl = QtWidgets.QLabel(f"🏷️ {tags}")
            tags_lbl.setStyleSheet("color:#aaa; background: #2d2d2d; padding: 2px 6px; border-radius: 3px;")
            tags_lbl.setTextInteractionFlags(QtCore.Qt.TextSelectableByMouse)
            header_row.addWidget(tags_lbl)

        header_row.addStretch()
        layout.addLayout(header_row)

        separator = QtWidgets.QFrame()
        separator.setFrameShape(QtWidgets.QFrame.HLine)
        separator.setStyleSheet("color: #444;")
        layout.addWidget(separator)

        login_domain_layout = QtWidgets.QVBoxLayout()

        login_domain_label = QtWidgets.QLabel("👤 Логин + Домен:")
        login_domain_label.setStyleSheet("color: #888; font-size: 12px; font-weight: bold; margin-bottom: 4px;")
        login_domain_layout.addWidget(login_domain_label)

        username = self.entry.username or 'Не указан'
        domain = self.entry.domain or 'Не указан'

        if username != "Не указан" and domain != "Не указан":
            login_domain_text = f"{username}@{domain}"
        elif username != "Не указан":
            login_domain_text = username
        elif domain != "Не указан":
            login_domain_text = domain
        else:
            login_domain_text = "Не указано"

        login_domain_value = QtWidgets.QLabel(login_domain_text)
        login_domain_value.setStyleSheet(
            "font-size: 13px; padding: 8px; background: #2d2d2d; border-radius: 4px; border: 1px solid #444;")
        login_domain_value.setTextInteractionFlags(QtCore.Qt.TextSelectableByMouse)
        login_domain_value.setWordWrap(True)
        login_domain_layout.addWidget(login_domain_value)

        layout.addLayout(login_domain_layout)

        pw_layout = QtWidgets.QVBoxLayout()
        pw_label = QtWidgets.QLabel("🔒 Пароль:")
        pw_label.setStyleSheet("color: #888; font-size: 12px; margin-top: 8px; font-weight: bold; margin-bottom: 4px;")
        pw_layout.addWidget(pw_label)

        pw_value = QtWidgets.QLabel(self.entry.password or '')
        pw_value.setFont(QtGui.QFont("Courier", 11))
        pw_value.setStyleSheet("background: #2d2d2d; padding: 8px; border-radius: 4px; border: 1px solid #444;")
        pw_value.setTextInteractionFlags(QtCore.Qt.TextSelectableByMouse)
        pw_layout.addWidget(pw_value)
        layout.addLayout(pw_layout)

        notes = self.entry.notes or ''
        if notes:
            notes_layout = QtWidgets.QVBoxLayout()
            notes_label = QtWidgets.QLabel("📝 Заметки:")
            notes_label.setStyleSheet(
                "color: #888; font-size: 12px; margin-top: 8px; font-weight: bold; margin-bottom: 4px;")
            notes_layout.addWidget(notes_label)

            notes_value = QtWidgets.QLabel(notes)
            notes_value.setWordWrap(True)
            notes_value.setStyleSheet(
                "color:#ccc; background: #2d2d2d; padding: 8px; border-radius: 4px; border: 1px solid #444;")
            notes_value.setTextInteractionFlags(QtCore.Qt.TextSelectableByMouse)
            notes_value.setMinimumHeight(60)
            notes_layout.addWidget(notes_value)
            layout.addLayout(notes_layout)

        dates_layout = QtWidgets.QHBoxLayout()
        created = self.entry.created_at or ''
        if created:
            try:
                created_str = format_date(created)
                created_lbl = QtWidgets.QLabel(f"📅 Создано: {created_str}")
                created_lbl.setStyleSheet("color: #666; font-size: 11px;")
                dates_layout.addWidget(created_lbl)
            except:
                pass

        dates_layout.addStretch()
        layout.addLayout(dates_layout)

        btn_layout = QtWidgets.QHBoxLayout()

        self.edit_btn = QtWidgets.QPushButton("✏️ Редактировать")
        self.edit_btn.clicked.connect(self.on_edit)

        close_btn = QtWidgets.QPushButton("Закрыть")
        close_btn.clicked.connect(self.reject)

        btn_layout.addWidget(self.edit_btn)
        btn_layout.addStretch()
        btn_layout.addWidget(close_btn)

        layout.addLayout(btn_layout)

    def on_edit(self):
        """Обработка нажатия кнопки редактирования"""
        self.done(2)  # Специальный код для редактирования