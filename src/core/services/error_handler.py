"""Централизованная обработка ошибок"""

from PySide6 import QtWidgets


class ErrorHandler:
    """Централизованная обработка ошибок"""

    @staticmethod
    def show_error(parent, message: str, detail: str = ""):
        """Показать диалог ошибки"""
        msg = QtWidgets.QMessageBox(parent)
        msg.setIcon(QtWidgets.QMessageBox.Critical)
        msg.setText(message)
        msg.setWindowTitle("Ошибка")

        if detail:
            msg.setDetailedText(detail)

        msg.exec()

    @staticmethod
    def show_warning(parent, message: str, detail: str = ""):
        """Показать диалог предупреждения"""
        msg = QtWidgets.QMessageBox(parent)
        msg.setIcon(QtWidgets.QMessageBox.Warning)
        msg.setText(message)
        msg.setWindowTitle("Предупреждение")

        if detail:
            msg.setDetailedText(detail)

        msg.exec()

    @staticmethod
    def show_info(parent, message: str):
        """Показать информационное сообщение"""
        msg = QtWidgets.QMessageBox(parent)
        msg.setIcon(QtWidgets.QMessageBox.Information)
        msg.setText(message)
        msg.setWindowTitle("Информация")
        msg.exec()

    @staticmethod
    def handle_database_error(parent, error: Exception, operation: str = ""):
        """Централизованная обработка ошибок БД"""
        error_msg = ""

        if "неверный пароль" in str(error).lower() or "invalid token" in str(error).lower():
            error_msg = "Неверный пароль базы данных"
        elif "файл не найден" in str(error).lower() or "file not found" in str(error).lower():
            error_msg = "Файл базы данных не найден"
        elif "уже существует" in str(error).lower():
            error_msg = "Файл базы данных уже существует"
        else:
            error_msg = f"Ошибка {operation}: {str(error)}"

        ErrorHandler.show_error(parent, error_msg)

    @staticmethod
    def show_question(parent, title: str, question: str) -> bool:
        """Показать вопрос с подтверждением"""
        reply = QtWidgets.QMessageBox.question(
            parent, title, question,
            QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No,
            QtWidgets.QMessageBox.No
        )
        return reply == QtWidgets.QMessageBox.Yes