"""Модели данных"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional, Dict, Any


@dataclass
class PasswordEntry:
    """Модель записи пароля"""
    id: Optional[int] = None
    account_type: str = ""
    domain: str = ""
    username: str = ""
    password: str = ""
    tags: str = ""
    marker_color: str = ""
    notes: str = ""
    created_at: Optional[str] = None
    updated_at: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'PasswordEntry':
        """Создание объекта из словаря"""
        return cls(**{k: v for k, v in data.items() if k in cls.__annotations__})

    def to_dict(self) -> Dict[str, Any]:
        """Преобразование в словарь"""
        return {
            'id': self.id,
            'account_type': self.account_type,
            'domain': self.domain,
            'username': self.username,
            'password': self.password,
            'tags': self.tags,
            'marker_color': self.marker_color,
            'notes': self.notes,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }

    def validate(self) -> bool:
        """Базовая валидация данных"""
        return bool(self.account_type and (self.username or self.domain))