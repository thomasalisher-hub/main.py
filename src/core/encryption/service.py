"""Сервис шифрования данных"""

import sqlite3
from typing import Tuple, Optional
from cryptography.fernet import Fernet, InvalidToken

from .key_derivation import derive_key_from_password, generate_salt


class EncryptionService:
    """Сервис для шифрования и дешифрования данных"""

    def __init__(self):
        self.fernet: Optional[Fernet] = None
        self.salt: Optional[bytes] = None

    def initialize_new(self, password: str) -> bool:
        """Инициализация для новой базы данных"""
        self.salt = generate_salt()
        key = derive_key_from_password(password, self.salt)
        self.fernet = Fernet(key)
        return True

    def initialize_existing(self, db_path: str, password: str) -> bool:
        """Инициализация для существующей базы данных"""
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        try:
            cursor.execute("SELECT salt, verify_token FROM meta LIMIT 1")
            row = cursor.fetchone()
            if not row:
                return False

            self.salt = row[0]
            verify_token = row[1]

            key = derive_key_from_password(password, self.salt)
            candidate = Fernet(key)

            # Проверяем пароль
            decrypted = candidate.decrypt(verify_token)
            if decrypted != b"verify-token-v1":
                return False

            self.fernet = candidate
            return True

        except InvalidToken:
            return False
        finally:
            conn.close()

    def change_password(self, old_password: str, new_password: str,
                        conn: sqlite3.Connection) -> bool:
        """Смена пароля с перешифровкой данных"""
        if not self.fernet:
            return False

        # Проверяем старый пароль
        test_key = derive_key_from_password(old_password, self.salt)
        test_fernet = Fernet(test_key)

        try:
            test_fernet.decrypt(self.fernet.encrypt(b"test"))
        except InvalidToken:
            return False

        # Создаем новый ключ
        new_salt = generate_salt()
        new_key = derive_key_from_password(new_password, new_salt)
        new_fernet = Fernet(new_key)

        # Перешифровываем все данные
        cursor = conn.cursor()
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
        cursor.execute("UPDATE meta SET salt = ?, verify_token = ?",
                       (new_salt, new_verify_token))

        conn.commit()

        # Обновляем текущий сервис
        self.salt = new_salt
        self.fernet = new_fernet

        return True

    def encrypt(self, plaintext: str) -> bytes:
        """Шифрование текста"""
        if not self.fernet:
            raise RuntimeError("Сервис шифрования не инициализирован")
        return self.fernet.encrypt(plaintext.encode('utf-8'))

    def decrypt(self, ciphertext: bytes) -> str:
        """Дешифрование текста"""
        if not self.fernet:
            raise RuntimeError("Сервис шифрования не инициализирован")
        if ciphertext is None:
            return ""
        try:
            return self.fernet.decrypt(ciphertext).decode('utf-8')
        except InvalidToken:
            return "<НЕВЕРНЫЙ_ПАРОЛЬ>"

    def get_metadata(self) -> Tuple[bytes, bytes]:
        """Получение метаданных для сохранения в БД"""
        if not self.fernet or not self.salt:
            raise RuntimeError("Сервис шифрования не инициализирован")

        verify_token = self.fernet.encrypt(b"verify-token-v1")
        return self.salt, verify_token

    def derive_key_from_password(self, password: str, salt: bytes) -> bytes:
        """Получение ключа из пароля (вынесенный метод)"""
        from .key_derivation import derive_key_from_password as derive_key
        return derive_key(password, salt)

    def generate_salt(self) -> bytes:
        """Генерация соли (вынесенный метод)"""
        from .key_derivation import generate_salt as gen_salt
        return gen_salt()