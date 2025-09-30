"""Кастомный заголовок таблицы"""

from PySide6 import QtWidgets, QtCore, QtGui


class CustomHeaderView(QtWidgets.QHeaderView):
    def __init__(self, orientation, parent=None):
        super().__init__(orientation, parent)
        self.setSectionsClickable(True)
        self.setSortIndicatorShown(False)
        self.setSectionsMovable(True)
        self.setDefaultSectionSize(100)
        self.setCascadingSectionResizes(True)
        self.setStretchLastSection(True)

    def paintSection(self, painter, rect, logicalIndex):
        painter.save()

        # Получаем тему из родительского окна
        theme = "dark"
        parent = self.parent()
        while parent:
            if hasattr(parent, 'config'):
                theme = parent.config.get('theme', 'dark')
                break
            parent = parent.parent()

        if theme == 'dark':
            painter.fillRect(rect, QtGui.QColor(45, 45, 45))
            text_color = QtGui.QColor(255, 255, 255)
            border_color = QtGui.QColor(60, 60, 60)
        else:
            painter.fillRect(rect, QtGui.QColor(230, 230, 230))
            text_color = QtGui.QColor(0, 0, 0)
            border_color = QtGui.QColor(200, 200, 200)

        painter.setPen(border_color)
        painter.drawLine(rect.topRight(), rect.bottomRight())
        painter.drawLine(rect.bottomLeft(), rect.bottomRight())

        model = self.model()
        if model:
            text = model.headerData(logicalIndex, self.orientation(), QtCore.Qt.DisplayRole)
            if text:
                painter.setPen(text_color)
                painter.setFont(QtGui.QFont("Arial", 9, QtGui.QFont.Bold))

                text_rect = QtCore.QRect(rect)
                text_rect.setLeft(text_rect.left() + 8)
                text_rect.setRight(text_rect.right() - 25)

                painter.drawText(text_rect, QtCore.Qt.AlignLeft | QtCore.Qt.AlignVCenter, text)

        if self.sortIndicatorSection() == logicalIndex:
            arrow_color = QtGui.QColor(170, 170, 170) if theme == 'dark' else QtGui.QColor(100, 100, 100)
            painter.setPen(arrow_color)
            painter.setFont(QtGui.QFont("Arial", 10, QtGui.QFont.Bold))
            arrow_rect = QtCore.QRect(rect)
            arrow_rect.setLeft(rect.right() - 20)
            arrow_rect.setWidth(16)
            arrow = "▲" if self.sortIndicatorOrder() == QtCore.Qt.AscendingOrder else "▼"
            painter.drawText(arrow_rect, QtCore.Qt.AlignCenter, arrow)

        painter.restore()