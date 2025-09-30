"""Валидаторы данных"""

import re


def validate_email(email: str) -> bool:
    """Валидация email адреса"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_url(url: str) -> bool:
    """Валидация URL"""
    pattern = r'^https?://[^\s/$.?#].[^\s]*$'
    return bool(re.match(pattern, url))


def validate_password_strength(password: str) -> dict:
    """Валидация силы пароля"""
    result = {
        'is_valid': True,
        'errors': [],
        'score': 0
    }

    if len(password) < 8:
        result['is_valid'] = False
        result['errors'].append("Пароль должен содержать минимум 8 символов")
    else:
        result['score'] += 1

    if not any(c.islower() for c in password):
        result['errors'].append("Добавьте строчные буквы")
    else:
        result['score'] += 1

    if not any(c.isupper() for c in password):
        result['errors'].append("Добавьте заглавные буквы")
    else:
        result['score'] += 1

    if not any(c.isdigit() for c in password):
        result['errors'].append("Добавьте цифры")
    else:
        result['score'] += 1

    if not any(c in "!@#$%^&*()_+-=[]{}|;:,.<>?" for c in password):
        result['errors'].append("Добавьте специальные символы")
    else:
        result['score'] += 1

    return result


def validate_entry_data(entry_data: dict) -> tuple[bool, str]:
    """Валидация данных записи"""
    if not entry_data.get('account_type'):
        return False, "Тип аккаунта обязателен для заполнения"

    if not entry_data.get('domain') and not entry_data.get('username'):
        return False, "Заполните хотя бы одно поле: домен или логин"

    # Проверка длины полей
    if len(entry_data.get('account_type', '')) > 100:
        return False, "Тип аккаунта слишком длинный"

    if len(entry_data.get('domain', '')) > 200:
        return False, "Домен слишком длинный"

    if len(entry_data.get('username', '')) > 150:
        return False, "Логин слишком длинный"

    if len(entry_data.get('password', '')) > 500:
        return False, "Пароль слишком длинный"

    return True, ""


def validate_database_file(file_path: str) -> tuple[bool, str]:
    """Валидация файла базы данных"""
    if not os.path.exists(file_path):
        return False, "Файл не существует"

    if not file_path.endswith('.db'):
        return False, "Файл должен иметь расширение .db"

    try:
        # Проверяем, что это SQLite база
        import sqlite3
        conn = sqlite3.connect(file_path)
        cursor = conn.cursor()

        # Проверяем наличие необходимых таблиц
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name IN ('meta', 'entries')")
        tables = cursor.fetchall()
        conn.close()

        if len(tables) < 2:
            return False, "Файл не является корректной базой данных DarkShield"

        return True, ""

    except Exception as e:
        return False, f"Ошибка проверки файла: {str(e)}"