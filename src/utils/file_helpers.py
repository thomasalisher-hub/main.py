"""Вспомогательные функции для работы с файлами"""

import os
import shutil
from datetime import datetime


def ensure_directory_exists(path: str) -> bool:
    """Создание директории, если она не существует"""
    try:
        os.makedirs(path, exist_ok=True)
        return True
    except Exception:
        return False


def get_file_size(path: str) -> int:
    """Получение размера файла в байтах"""
    try:
        return os.path.getsize(path)
    except Exception:
        return 0


def is_file_locked(filepath: str) -> bool:
    """Проверка, заблокирован ли файл"""
    try:
        with open(filepath, 'a'):
            pass
        return False
    except IOError:
        return True


def backup_file(filepath: str, backup_dir: str = None) -> str:
    """Создание резервной копии файла"""
    if backup_dir is None:
        backup_dir = os.path.join(os.path.dirname(filepath), "backups")

    ensure_directory_exists(backup_dir)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = os.path.basename(filepath)
    name, ext = os.path.splitext(filename)
    backup_name = f"{name}_backup_{timestamp}{ext}"
    backup_path = os.path.join(backup_dir, backup_name)

    shutil.copy2(filepath, backup_path)
    return backup_path