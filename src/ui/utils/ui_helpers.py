"""Вспомогательные функции для UI"""

from datetime import datetime


def format_date(date_string: str) -> str:
    """Форматирует дату в читаемый вид"""
    if not date_string:
        return ""
    try:
        dt = datetime.fromisoformat(date_string.replace('Z', '+00:00'))
        return dt.strftime("%d.%m.%Y %H:%M")
    except:
        return date_string


def now_iso() -> str:
    """Текущее время в ISO формате"""
    return datetime.now().isoformat(timespec='seconds')