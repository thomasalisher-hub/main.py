"""Сервис для работы с паролями"""

import secrets
import string
from typing import Dict, List


class PasswordService:
    """Сервис для генерации и проверки паролей"""

    @staticmethod
    def generate_password(length: int = 16, use_upper: bool = True,
                          use_lower: bool = True, use_digits: bool = True,
                          use_symbols: bool = True) -> str:
        """Генерация безопасного пароля"""
        chars = ""
        if use_upper:
            chars += string.ascii_uppercase
        if use_lower:
            chars += string.ascii_lowercase
        if use_digits:
            chars += string.digits
        if use_symbols:
            chars += "!@#$%^&*()_+-=[]{}|;:,.<>?"

        if not chars:
            chars = string.ascii_letters + string.digits

        return ''.join(secrets.choice(chars) for _ in range(length))

    @staticmethod
    def check_password_strength(password: str) -> Dict[str, any]:
        """Проверка силы пароля"""
        score = 0
        feedback = []

        if len(password) >= 8:
            score += 1
        else:
            feedback.append("Пароль должен содержать минимум 8 символов")

        if any(c.islower() for c in password):
            score += 1
        else:
            feedback.append("Добавьте строчные буквы")

        if any(c.isupper() for c in password):
            score += 1
        else:
            feedback.append("Добавьте заглавные буквы")

        if any(c.isdigit() for c in password):
            score += 1
        else:
            feedback.append("Добавьте цифры")

        if any(c in "!@#$%^&*()_+-=[]{}|;:,.<>?" for c in password):
            score += 1
        else:
            feedback.append("Добавьте специальные символы")

        # Определяем уровень силы
        if score >= 4:
            strength = "strong"
            strength_text = "Сильный"
        elif score >= 3:
            strength = "medium"
            strength_text = "Средний"
        else:
            strength = "weak"
            strength_text = "Слабый"

        return {
            "score": score,
            "strength": strength,
            "strength_text": strength_text,
            "feedback": feedback
        }