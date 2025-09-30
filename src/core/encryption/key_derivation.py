"""Функции для получения ключей шифрования"""

import base64
import secrets
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.backends import default_backend

from ...config.constants import KDF_ITERATIONS


def derive_key_from_password(password: str, salt: bytes) -> bytes:
    """Получение ключа из пароля"""
    password_bytes = password.encode('utf-8')
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=KDF_ITERATIONS,
        backend=default_backend()
    )
    key = base64.urlsafe_b64encode(kdf.derive(password_bytes))
    return key


def generate_salt() -> bytes:
    """Генерация соли"""
    return secrets.token_bytes(16)