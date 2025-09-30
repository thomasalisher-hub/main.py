"""Менеджер базы данных"""

import os
import sqlite3
from typing import List, Optional, Dict, Any
from cryptography.fernet import Fernet, InvalidToken

from ..encryption.service import EncryptionService
from .models import PasswordEntry


class DatabaseManager:
    """Управление базой данных паролей"""

    def __init__(self, db_path: str):
        self.db_path = db_path
        self.conn: Optional[sqlite3.Connection] = None
        self.encryption: Optional[EncryptionService] = None

    def create_new_db(self, password: str) -> bool:
        """Создание новой базы данных"""
        if os.path.exists(self.db_path):
            raise FileExistsError("Файл базы данных уже существует.")

        self.encryption = EncryptionService()
        self.encryption.initialize_new(password)

        self.conn = sqlite3.connect(self.db_path)
        self._create_tables()
        self._save_metadata()

        return True

    def open_existing_db(self, password: str) -> bool:
        """Открытие существующей базы данных"""
        if not os.path.exists(self.db_path):
            raise FileNotFoundError("База данных не найдена.")

        self.encryption = EncryptionService()
        if not self.encryption.initialize_existing(self.db_path, password):
            return False

        self.conn = sqlite3.connect(self.db_path)
        return True

    def change_password(self, old_password: str, new_password: str) -> bool:
        """Смена пароля базы данных"""
        if not self.encryption:
            raise RuntimeError("База данных не открыта")

        return self.encryption.change_password(old_password, new_password, self.conn)

    def add_entry(self, entry: PasswordEntry) -> int:
        """Добавление новой записи"""
        if not self.conn or not self.encryption:
            raise RuntimeError("База данных не открыта")

        cursor = self.conn.cursor()

        # Шифруем чувствительные данные
        username_enc = self.encryption.encrypt(entry.username) if entry.username else None
        password_enc = self.encryption.encrypt(entry.password) if entry.password else None
        notes_enc = self.encryption.encrypt(entry.notes) if entry.notes else None

        from datetime import datetime, timezone
        now = datetime.now(timezone.utc).isoformat()

        cursor.execute("""
            INSERT INTO entries 
            (account_type, domain, username_enc, password_enc, tags, marker_color, notes_enc, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (entry.account_type, entry.domain, username_enc, password_enc,
              entry.tags, entry.marker_color, notes_enc, now, now))

        self.conn.commit()
        return cursor.lastrowid

    def update_entry(self, entry: PasswordEntry) -> bool:
        """Обновление записи"""
        if not self.conn or not self.encryption:
            raise RuntimeError("База данных не открыта")

        cursor = self.conn.cursor()

        # Шифруем чувствительные данные
        username_enc = self.encryption.encrypt(entry.username) if entry.username else None
        password_enc = self.encryption.encrypt(entry.password) if entry.password else None
        notes_enc = self.encryption.encrypt(entry.notes) if entry.notes else None

        from datetime import datetime, timezone
        now = datetime.now(timezone.utc).isoformat()

        cursor.execute("""
            UPDATE entries 
            SET account_type=?, domain=?, username_enc=?, password_enc=?, 
                tags=?, marker_color=?, notes_enc=?, updated_at=?
            WHERE id=?
        """, (entry.account_type, entry.domain, username_enc, password_enc,
              entry.tags, entry.marker_color, notes_enc, now, entry.id))

        self.conn.commit()
        return cursor.rowcount > 0

    def delete_entry(self, entry_id: int) -> bool:
        """Удаление записи"""
        if not self.conn:
            raise RuntimeError("База данных не открыта")

        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM entries WHERE id=?", (entry_id,))
        self.conn.commit()
        return cursor.rowcount > 0

    def list_entries(self, filters: Optional[Dict[str, str]] = None,
                     search_text: Optional[str] = None) -> List[PasswordEntry]:
        """Получение списка записей с фильтрацией"""
        if not self.conn or not self.encryption:
            raise RuntimeError("База данных не открыта")

        cursor = self.conn.cursor()
        query = """
            SELECT id, account_type, domain, username_enc, password_enc, 
                   tags, marker_color, notes_enc, created_at, updated_at 
            FROM entries
        """

        conditions = []
        params = []

        if filters:
            if filters.get('account_type'):
                conditions.append("account_type = ?")
                params.append(filters['account_type'])
            if filters.get('tags'):
                conditions.append("tags LIKE ?")
                params.append(f"%{filters['tags']}%")
            if filters.get('domain'):
                conditions.append("domain = ?")
                params.append(filters['domain'])

        if search_text:
            search_pattern = f"%{search_text}%"
            # Расширяем условия поиска
            conditions.append("""
                (id LIKE ? OR account_type LIKE ? OR domain LIKE ? 
                OR tags LIKE ? OR username_enc LIKE ? OR notes_enc LIKE ?)
            """)
            # Для зашифрованных полей нужен особый подход
            # Временное решение - ищем только в незашифрованных полях
            params.extend([search_pattern, search_pattern, search_pattern,
                           search_pattern, search_pattern, search_pattern])

        if conditions:
            query += " WHERE " + " AND ".join(conditions)

        query += " ORDER BY account_type, domain, updated_at DESC"
        cursor.execute(query, params)

        entries = []
        for row in cursor.fetchall():
            entry = PasswordEntry(
                id=row[0],
                account_type=row[1],
                domain=row[2],
                username=self.encryption.decrypt(row[3]) if row[3] else "",
                password=self.encryption.decrypt(row[4]) if row[4] else "",
                tags=row[5] or "",
                marker_color=row[6] or "",
                notes=self.encryption.decrypt(row[7]) if row[7] else "",
                created_at=row[8],
                updated_at=row[9]
            )
            entries.append(entry)

        return entries

    def export_csv(self, csv_path: str) -> bool:
        """Экспорт данных в CSV"""
        import csv
        entries = self.list_entries()

        with open(csv_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['id', 'account_type', 'domain', 'username', 'password',
                             'tags', 'marker_color', 'notes', 'created_at', 'updated_at'])

            for entry in entries:
                writer.writerow([
                    entry.id, entry.account_type, entry.domain, entry.username,
                    entry.password, entry.tags, entry.marker_color, entry.notes,
                    entry.created_at, entry.updated_at
                ])

        return True

    def close(self):
        """Закрытие соединения с базой данных"""
        if self.conn:
            self.conn.close()
            self.conn = None
            self.encryption = None

    def _create_tables(self):
        """Создание таблиц базы данных"""
        cursor = self.conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS meta (
                id INTEGER PRIMARY KEY,
                salt BLOB NOT NULL,
                verify_token BLOB NOT NULL
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS entries (
                id INTEGER PRIMARY KEY,
                account_type TEXT,
                domain TEXT,
                username_enc BLOB,
                password_enc BLOB,
                tags TEXT,
                marker_color TEXT,
                notes_enc BLOB,
                created_at TEXT,
                updated_at TEXT
            )
        """)

        self.conn.commit()

    def _save_metadata(self):
        """Сохранение метаданных шифрования"""
        if not self.encryption:
            raise RuntimeError("Сервис шифрования не инициализирован")

        cursor = self.conn.cursor()
        salt, verify_token = self.encryption.get_metadata()

        cursor.execute("INSERT INTO meta (salt, verify_token) VALUES (?, ?)",
                       (salt, verify_token))
        self.conn.commit()

    def change_password(self, old_password: str, new_password: str) -> bool:
        """Смена пароля базы данных с перешифровкой"""
        if not self.conn or not self.encryption:
            raise RuntimeError("База данных не открыта")

        # Проверяем старый пароль
        test_key = self.encryption.derive_key_from_password(old_password, self.salt)
        test_fernet = Fernet(test_key)

        try:
            # Пробуем расшифровать тестовые данные
            cursor = self.conn.cursor()
            cursor.execute("SELECT verify_token FROM meta LIMIT 1")
            verify_token = cursor.fetchone()[0]
            test_fernet.decrypt(verify_token)
        except InvalidToken:
            raise ValueError("Неверный старый пароль")

        # Создаем новый ключ
        new_salt = self.encryption.generate_salt()
        new_key = self.encryption.derive_key_from_password(new_password, new_salt)
        new_fernet = Fernet(new_key)

        # Перешифровываем все записи
        cursor.execute("SELECT id, username_enc, password_enc, notes_enc FROM entries")
        entries = cursor.fetchall()

        for entry_id, username_enc, password_enc, notes_enc in entries:
            # Дешифруем старыми ключами
            username = self.fernet.decrypt(username_enc).decode('utf-8') if username_enc else ""
            password = self.fernet.decrypt(password_enc).decode('utf-8') if password_enc else ""
            notes = self.fernet.decrypt(notes_enc).decode('utf-8') if notes_enc else ""

            # Шифруем новыми ключами
            new_username_enc = new_fernet.encrypt(username.encode('utf-8')) if username else None
            new_password_enc = new_fernet.encrypt(password.encode('utf-8')) if password else None
            new_notes_enc = new_fernet.encrypt(notes.encode('utf-8')) if notes else None

            cursor.execute("""
                UPDATE entries 
                SET username_enc = ?, password_enc = ?, notes_enc = ?
                WHERE id = ?
            """, (new_username_enc, new_password_enc, new_notes_enc, entry_id))

        # Обновляем метаданные
        new_verify_token = new_fernet.encrypt(b"verify-token-v1")
        cursor.execute("UPDATE meta SET salt = ?, verify_token = ?", (new_salt, new_verify_token))

        self.conn.commit()

        # Обновляем текущий сервис
        self.encryption.salt = new_salt
        self.encryption.fernet = new_fernet

        return True

    def get_statistics(self) -> Dict[str, any]:
        """Получение статистики по базе данных"""
        if not self.conn:
            raise RuntimeError("База данных не открыта")

        cursor = self.conn.cursor()

        # Общее количество записей
        cursor.execute("SELECT COUNT(*) FROM entries")
        total_entries = cursor.fetchone()[0]

        # Статистика по типам аккаунтов
        cursor.execute("SELECT account_type, COUNT(*) FROM entries GROUP BY account_type")
        type_stats = dict(cursor.fetchall())

        # Статистика по маркерам
        cursor.execute("SELECT marker_color, COUNT(*) FROM entries GROUP BY marker_color")
        marker_stats = dict(cursor.fetchall())

        # Последнее обновление
        cursor.execute("SELECT MAX(updated_at) FROM entries")
        last_update = cursor.fetchone()[0]

        return {
            'total_entries': total_entries,
            'type_stats': type_stats,
            'marker_stats': marker_stats,
            'last_update': last_update,
            'domains_count': len(self.get_unique_domains()),
            'tags_count': len(self.get_unique_tags())
        }

    def get_unique_domains(self) -> List[str]:
        """Получение уникальных доменов"""
        if not self.conn:
            return []

        cursor = self.conn.cursor()
        cursor.execute("SELECT DISTINCT domain FROM entries WHERE domain IS NOT NULL AND domain != ''")
        return [row[0] for row in cursor.fetchall()]

    def get_unique_tags(self) -> List[str]:
        """Получение уникальных тегов"""
        if not self.conn:
            return []

        cursor = self.conn.cursor()
        cursor.execute("SELECT DISTINCT tags FROM entries WHERE tags IS NOT NULL AND tags != ''")
        all_tags = []
        for row in cursor.fetchall():
            all_tags.extend([tag.strip() for tag in row[0].split(',') if tag.strip()])

        return list(set(all_tags))

    def import_from_csv(self, csv_path: str) -> int:
        """Импорт данных из CSV файла"""
        if not self.conn or not self.encryption:
            raise RuntimeError("База данных не открыта")

        import csv
        imported_count = 0

        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)

            for row in reader:
                try:
                    # Пропускаем строки без обязательных полей
                    if not row.get('account_type'):
                        continue

                    # Создаем запись
                    entry = PasswordEntry(
                        account_type=row.get('account_type', ''),
                        domain=row.get('domain', ''),
                        username=row.get('username', ''),
                        password=row.get('password', ''),
                        tags=row.get('tags', ''),
                        marker_color=row.get('marker_color', ''),
                        notes=row.get('notes', '')
                    )

                    # Добавляем в БД
                    self.add_entry(entry)
                    imported_count += 1

                except Exception as e:
                    print(f"Ошибка импорта строки {row}: {e}")
                    continue

        return imported_count