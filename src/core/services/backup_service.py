"""Сервис резервного копирования"""

import os
import shutil
from datetime import datetime


class BackupService:
    """Сервис для создания резервных копий"""

    @staticmethod
    def create_backup(db_path: str, backup_dir: str = None) -> str:
        """Создание резервной копии базы данных"""
        if backup_dir is None:
            backup_dir = os.path.join(os.path.dirname(db_path), "backups")

        os.makedirs(backup_dir, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        base_name = os.path.splitext(os.path.basename(db_path))[0]
        backup_name = f"{base_name}_backup_{timestamp}.db"
        backup_path = os.path.join(backup_dir, backup_name)

        shutil.copy2(db_path, backup_path)
        return backup_path

    @staticmethod
    def get_available_backups(backup_dir: str) -> list:
        """Получение списка доступных резервных копий"""
        if not os.path.exists(backup_dir):
            return []

        backups = []
        for file in os.listdir(backup_dir):
            if file.endswith('.db') and 'backup' in file:
                file_path = os.path.join(backup_dir, file)
                backups.append({
                    'name': file,
                    'path': file_path,
                    'size': os.path.getsize(file_path),
                    'modified': datetime.fromtimestamp(os.path.getmtime(file_path))
                })

        return sorted(backups, key=lambda x: x['modified'], reverse=True)