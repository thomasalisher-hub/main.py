"""Виджет поиска"""

from PySide6 import QtWidgets, QtCore, QtGui


class SearchLineEdit(QtWidgets.QLineEdit):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setPlaceholderText("Поиск по ID, типу, домену, тегам...")

        self.left_icon = QtWidgets.QLabel(self)
        self.left_icon.setText("🔍")
        self.left_icon.setFixedWidth(20)
        self.left_icon.setAlignment(QtCore.Qt.AlignCenter)
        self.left_icon.setStyleSheet("color: #888;")

        self.clear_button = QtWidgets.QToolButton(self)
        self.clear_button.setText("×")
        self.clear_button.setCursor(QtCore.Qt.ArrowCursor)
        self.clear_button.setStyleSheet("""
            QToolButton {
                border: none;
                background: transparent;
                color: #666;
                font-size: 16px;
                font-weight: bold;
                padding: 0px;
                margin: 0px;
                width: 16px;
                height: 16px;
            }
            QToolButton:hover {
                color: #ccc;
                background: #444;
                border-radius: 8px;
            }
        """)
        self.clear_button.setToolTip("Очистить (Esc)")
        self.clear_button.clicked.connect(self.clear)
        self.clear_button.hide()

        self.textChanged.connect(self.update_clear_button)
        self.update_clear_button("")

        self.setStyleSheet("QLineEdit { padding-left: 26px; }")

    def resizeEvent(self, event):
        clear_size = self.clear_button.sizeHint()
        frame_width = self.style().pixelMetric(QtWidgets.QStyle.PM_DefaultFrameWidth)

        clear_y = (self.height() - clear_size.height()) // 2
        self.clear_button.move(self.width() - frame_width - clear_size.width() - 6, clear_y)

        self.left_icon.move(6, (self.height() - self.left_icon.height()) // 2)

        right_padding = clear_size.width() + frame_width + 12
        self.setStyleSheet(f"QLineEdit {{ padding-right: {right_padding}px; padding-left: 26px; }}")

        super().resizeEvent(event)

    def update_clear_button(self, text):
        self.clear_button.setVisible(bool(text))

    def keyPressEvent(self, event):
        if event.key() == QtCore.Qt.Key_Escape and self.text():
            self.clear()
            event.accept()
        else:
            super().keyPressEvent(event)