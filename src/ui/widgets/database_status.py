"""Виджет статуса базы данных"""

from PySide6 import QtWidgets, QtCore


class DatabaseStatusWidget(QtWidgets.QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(30)
        layout = QtWidgets.QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self.status_label = QtWidgets.QLabel("🔴 Не подключено")
        self.status_label.setStyleSheet("""
            QLabel {
                color: #ff6b6b;
                font-weight: bold;
                font-size: 12px;
                padding: 4px 8px;
                background-color: #2d2d2d;
                border-radius: 4px;
                border: 1px solid #444;
            }
        """)

        layout.addWidget(self.status_label)

    def set_connected(self, connected: bool, db_name: str = ""):
        """Обновление статуса подключения"""
        if connected:
            self.status_label.setText(f"🟢 Подключено: {db_name}")
            self.status_label.setStyleSheet("""
                QLabel {
                    color: #51cf66;
                    font-weight: bold;
                    font-size: 12px;
                    padding: 4px 8px;
                    background-color: #2d2d2d;
                    border-radius: 4px;
                    border: 1px solid #444;
                }
            """)
        else:
            self.status_label.setText("🔴 Не подключено")
            self.status_label.setStyleSheet("""
                QLabel {
                    color: #ff6b6b;
                    font-weight: bold;
                    font-size: 12px;
                    padding: 4px 8px;
                    background-color: #2d2d2d;
                    border-radius: 4px;
                    border: 1px solid #444;
                }
            """)