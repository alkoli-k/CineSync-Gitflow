"""Константы клиента CineSync."""

SERVER_URL = "ws://127.0.0.1:8765"

AVAILABLE_GENRES = [
    "Хоррор", "Фантастика", "Триллер", "Детектив",
    "Комедия", "Драма", "Боевик", "Мультфильмы",
]

# Индексы экранов в QStackedWidget
SCREEN_AUTH = 0
SCREEN_LOBBY = 1
SCREEN_SWIPE = 2
SCREEN_MATCH = 3
