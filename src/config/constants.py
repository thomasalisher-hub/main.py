"""Константы приложения"""

DEFAULT_ACCOUNT_TYPES = [
    "Steam", "Email", "Социальные сети", "Банк", "Вебсайт", "Другое"
]

COLOR_MARKERS = {
    "": "⚪ Новый",
    "red": "🔴 Проблема",
    "yellow": "🟡 Работает",
    "green": "🟢 Свободный"
}

MARKER_EMOJIS = {
    "": "⚪",
    "red": "🔴",
    "yellow": "🟡",
    "green": "🟢"
}

MARKER_TOOLTIPS = {
    "": "Новый - без маркера",
    "red": "Проблема - требуется внимание",
    "yellow": "Работает - всё в порядке",
    "green": "Свободный - доступен для использования"
}

KDF_ITERATIONS = 200_000

# Горячие клавиши
DEFAULT_HOTKEYS = {
    "add_entry": "Ctrl+Alt+N",
    "edit_entry": "Ctrl+Alt+E",
    "delete_entry": "Ctrl+Alt+X",
    "clone_entry": "Ctrl+Alt+C",
    "clear_selection": "Esc",
    "copy_password": "Ctrl+Shift+C",
    "toggle_passwords": "Ctrl+Shift+H",
    "export_csv": "Ctrl+Shift+E",
    "focus_search": "Ctrl+F",
    "select_all": "Ctrl+A",
    "undo": "Ctrl+Z",
    "move_up": "Ctrl+Up",
    "move_down": "Ctrl+Down",
    "show_details": "Shift+Return",
    "change_password": "",
    "rename_db": "",
    "generate_password": "Ctrl+G",
    "show_dashboard": "Ctrl+D"
}