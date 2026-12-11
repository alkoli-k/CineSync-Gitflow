#Пакет репозиториев.

from .movies import save_movies_bulk, get_movies_filtered
from .reviews import get_reviews, save_reviews
from .matches import save_swipe, save_match, get_user_matches

__all__ = [
    "save_movies_bulk",
    "get_movies_filtered",
    "get_reviews",
    "save_reviews",
    "save_swipe",
    "save_match",
    "get_user_matches",
]
"""Объединяет функции из movies.py, reviews.py и
matches.py в единый интерфейс пакета repositories.

Корневой __init__.py делает саму директорию импортируемым пакетом
Python."""