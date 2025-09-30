"""Виджет дашборда со статистикой"""

from PySide6 import QtWidgets, QtCore
from ...core.services.password_service import PasswordService
from ...core.services.error_handler import ErrorHandler
from ...config.constants import MARKER_EMOJIS
from datetime import datetime


class DashboardWidget(QtWidgets.QWidget):
    """Виджет дашборда со статистикой"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent
        self.init_ui()

    def init_ui(self):
        layout = QtWidgets.QVBoxLayout(self)

        # Заголовок
        title = QtWidgets.QLabel("📊 Дашборд")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: white; margin: 10px;")
        layout.addWidget(title)

        # Контейнер для карточек статистики
        self.cards_container = QtWidgets.QWidget()
        cards_layout = QtWidgets.QHBoxLayout(self.cards_container)

        # Карточка общего количества
        self.total_card = self.create_stat_card("Всего записей", "0", "#505070", "📁")
        cards_layout.addWidget(self.total_card)

        # Карточка типов аккаунтов
        self.types_card = self.create_stat_card("Типы аккаунтов", "загрузка...", "#3d7b80", "🏷️")
        cards_layout.addWidget(self.types_card)

        # Карточка слабых паролей
        self.weak_card = self.create_stat_card("Слабых паролей", "0", "#b34747", "⚠️")
        cards_layout.addWidget(self.weak_card)

        # Карточка последнего обновления
        self.update_card = self.create_stat_card("Последнее обновление", "никогда", "#5a7d5a", "🕒")
        cards_layout.addWidget(self.update_card)

        layout.addWidget(self.cards_container)

        # Детальная статистика по типам
        self.details_group = QtWidgets.QGroupBox("📈 Детальная статистика")
        self.details_group.setStyleSheet("""
            QGroupBox {
                color: white;
                font-weight: bold;
                border: 1px solid #444;
                border-radius: 8px;
                margin-top: 15px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 8px 0 8px;
            }
        """)

        details_layout = QtWidgets.QVBoxLayout(self.details_group)
        self.details_label = QtWidgets.QLabel("Загрузка...")
        self.details_label.setStyleSheet("color: #ccc; font-size: 13px; padding: 10px;")
        self.details_label.setWordWrap(True)
        details_layout.addWidget(self.details_label)

        layout.addWidget(self.details_group)
        layout.addStretch()

    def create_stat_card(self, title: str, value: str, color: str, icon: str) -> QtWidgets.QWidget:
        """Создать карточку статистики"""
        card = QtWidgets.QWidget()
        card.setFixedSize(180, 100)
        card.setStyleSheet(f"""
            QWidget {{
                background-color: {color};
                border-radius: 8px;
                border: 1px solid #444;
            }}
        """)

        layout = QtWidgets.QVBoxLayout(card)
        layout.setContentsMargins(12, 12, 12, 12)

        # Верхняя строка с иконкой и заголовком
        top_layout = QtWidgets.QHBoxLayout()
        icon_label = QtWidgets.QLabel(icon)
        icon_label.setStyleSheet("font-size: 16px;")
        top_layout.addWidget(icon_label)

        title_label = QtWidgets.QLabel(title)
        title_label.setStyleSheet("color: white; font-size: 12px; font-weight: bold;")
        top_layout.addWidget(title_label)
        top_layout.addStretch()

        layout.addLayout(top_layout)

        # Значение
        value_label = QtWidgets.QLabel(value)
        value_label.setStyleSheet("color: white; font-size: 18px; font-weight: bold; margin-top: 5px;")
        value_label.setAlignment(QtCore.Qt.AlignCenter)
        layout.addWidget(value_label)

        return card

    def refresh_stats(self):
        """Обновить статистику"""
        if not self.parent.dbm:
            self.update_card_content(self.total_card, "Всего записей", "База не открыта")
            self.update_card_content(self.types_card, "Типы аккаунтов", "Нет данных")
            self.update_card_content(self.weak_card, "Слабых паролей", "0")
            self.update_card_content(self.update_card, "Последнее обновление", "никогда")
            self.details_label.setText("Откройте базу данных для просмотра статистики")
            return

        try:
            entries = self.parent.dbm.list_entries()

            # Общая статистика
            total = len(entries)
            self.update_card_content(self.total_card, "Всего записей", str(total))

            # Статистика по типам
            type_stats = {}
            weak_count = 0

            for entry in entries:
                acc_type = entry.account_type or 'Без типа'
                type_stats[acc_type] = type_stats.get(acc_type, 0) + 1

                # Проверка силы пароля
                password = entry.password or ''
                if password:
                    strength = PasswordService.check_password_strength(password)
                    if strength['strength'] == 'weak':
                        weak_count += 1

            # Обновляем карточки
            most_common_type = max(type_stats.items(), key=lambda x: x[1], default=('Нет данных', 0))
            self.update_card_content(self.types_card, "Типы аккаунтов",
                                     f"{most_common_type[0]}\n({most_common_type[1]})")

            weak_color = "#ff6b6b" if weak_count > 0 else "#51cf66"
            weak_icon = "⚠️" if weak_count > 0 else "✅"
            self.update_card_content(self.weak_card, "Слабых паролей", str(weak_count))
            self.weak_card.findChild(QtWidgets.QLabel).setText(weak_icon)  # Обновляем иконку

            current_time = datetime.now().strftime('%H:%M:%S')
            self.update_card_content(self.update_card, "Последнее обновление", current_time)

            # Детальная статистика
            details_text = "📊 Распределение по типам:\n\n"
            for acc_type, count in sorted(type_stats.items(), key=lambda x: x[1], reverse=True):
                percentage = (count / total) * 100 if total > 0 else 0
                bar = "█" * int(percentage / 5)  # Каждый █ = 5%
                details_text += f"• {acc_type}: {count} записей ({percentage:.1f}%)\n  {bar}\n\n"

            if weak_count > 0:
                details_text += f"⚠️ Внимание: найдено {weak_count} слабых паролей. Рекомендуется их обновить."
            else:
                details_text += "✅ Все пароли достаточно надежны!"

            self.details_label.setText(details_text)

        except Exception as e:
            ErrorHandler.show_error(self, "Ошибка загрузки статистики", str(e))

    def update_card_content(self, card: QtWidgets.QWidget, title: str, value: str):
        """Обновить содержимое карточки"""
        # Находим дочерние элементы и обновляем их
        for widget in card.findChildren(QtWidgets.QLabel):
            if widget.styleSheet().find("font-size: 12px") != -1:  # Заголовок
                widget.setText(title)
            elif widget.styleSheet().find("font-size: 18px") != -1:  # Значение
                widget.setText(value)