from .auth import authenticate_user, register_user
from .repositories import (
    get_movies_filtered,
    get_reviews,
    get_user_matches,
    save_match,
    save_movies_bulk,
    save_reviews,
    save_swipe,
)
from .repositories.movies import get_movies_count
from .schema import init_db

__all__ = [
    "authenticate_user",
    "register_user",
    "get_movies_filtered",
    "get_movies_count",
    "get_reviews",
    "get_user_matches",
    "save_match",
    "save_movies_bulk",
    "save_reviews",
    "save_swipe",
    "init_db",
]
