"""Темы оформления приложения"""

DARK_THEME = """
    QMainWindow, QDialog { background-color: #1e1e1e; color: white; }
    QWidget { background-color: #1e1e1e; color: white; }
    QHeaderView::section {
        background-color: #2d2d2d; color: white; padding: 6px;
        border: 1px solid #333;
    }
    QTableCornerButton::section { background-color: #2d2d2d; border: 1px solid #333; }
    QLineEdit, QComboBox, QPlainTextEdit {
        background-color: #2d2d2d; color: white; border: 1px solid #444;
        padding: 6px; border-radius: 3px;
    }
    QLineEdit:focus, QComboBox:focus, QPlainTextEdit:focus { border: 1px solid #666; }
    QComboBox QAbstractItemView { background-color: #2d2d2d; color: white; border: 1px solid #444; }
    QStatusBar { background-color: #2d2d2d; color: white; border-top: 1px solid #444; }
    QMessageBox, QInputDialog, QFileDialog { background-color: #1e1e1e; color: white; }
    QTabWidget::pane {
        border: 1px solid #444;
        background-color: #1e1e1e;
    }
    QTabWidget::tab-bar {
        alignment: center;
    }
    QTabBar::tab {
        background-color: #2d2d2d;
        color: white;
        padding: 8px 16px;
        margin: 2px;
        border: 1px solid #444;
        border-radius: 4px;
    }
    QTabBar::tab:selected {
        background-color: #505070;
        border: 1px solid #666;
    }
    QTabBar::tab:hover {
        background-color: #3d3d3d;
    }
    QTableWidget {
        background-color: #1e1e1e;
        color: white;
        border: 1px solid #444;
        outline: 0;
        gridline-color: #333;
    }
    QTableWidget::item {
        border: 1px solid #333;
        padding: 6px;
        color: white;
    }
    QTableWidget::item:selected {
        background-color: rgba(80,80,160,0.7);
        color: white;
    }
    QPushButton {
        background-color: #3d3d3d;
        color: white;
        border: 1px solid #444;
        padding: 8px 12px;
        border-radius: 4px;
        font-weight: bold;
    }
    QPushButton:hover {
        background-color: #4d4d4d;
    }
    QPushButton:pressed {
        background-color: #2d2d2d;
    }
"""

LIGHT_THEME = """
    QMainWindow, QDialog { background-color: #f5f5f5; color: #333333; }
    QWidget { background-color: #f5f5f5; color: #333333; }
    QHeaderView::section {
        background-color: #e0e0e0; color: #333333; padding: 6px;
        border: 1px solid #cccccc;
    }
    QTableCornerButton::section { background-color: #e0e0e0; border: 1px solid #cccccc; }
    QLineEdit, QComboBox, QPlainTextEdit {
        background-color: #ffffff; color: #333333; border: 1px solid #cccccc;
        padding: 6px; border-radius: 3px;
    }
    QLineEdit:focus, QComboBox:focus, QPlainTextEdit:focus { border: 1px solid #4a86e8; }
    QComboBox QAbstractItemView { background-color: #ffffff; color: #333333; border: 1px solid #cccccc; }
    QStatusBar { background-color: #e0e0e0; color: #333333; border-top: 1px solid #cccccc; }
    QMessageBox, QInputDialog, QFileDialog { background-color: #f5f5f5; color: #333333; }
    QTabWidget::pane {
        border: 1px solid #cccccc;
        background-color: #f5f5f5;
    }
    QTabWidget::tab-bar {
        alignment: center;
    }
    QTabBar::tab {
        background-color: #e0e0e0;
        color: #333333;
        padding: 8px 16px;
        margin: 2px;
        border: 1px solid #cccccc;
        border-radius: 4px;
    }
    QTabBar::tab:selected {
        background-color: #4a86e8;
        color: white;
        border: 1px solid #3a76d8;
    }
    QTabBar::tab:hover {
        background-color: #d0d0d0;
    }
    QTableWidget {
        background-color: #ffffff;
        color: #333333;
        border: 1px solid #cccccc;
        outline: 0;
        gridline-color: #dddddd;
    }
    QTableWidget::item {
        border: 1px solid #dddddd;
        padding: 6px;
        color: #333333;
    }
    QTableWidget::item:selected {
        background-color: rgba(100,100,200,0.7);
        color: white;
    }
    QPushButton {
        background-color: #e0e0e0;
        color: #333333;
        border: 1px solid #cccccc;
        padding: 8px 12px;
        border-radius: 4px;
        font-weight: bold;
    }
    QPushButton:hover {
        background-color: #d0d0d0;
    }
    QPushButton:pressed {
        background-color: #c0c0c0;
    }
"""