from .fallback import FALLBACK_MOVIES, get_all_fallback_movies #локалка
from .links import build_watch_links
from .movies import fetch_movies_by_genres, fetch_movies_by_titles, fetch_movies_from_kp
from .reviews import fetch_reviews_from_kp

__all__ = [
    "FALLBACK_MOVIES",
    "fetch_movies_from_kp",
    "fetch_reviews_from_kp",
    "fetch_movies_by_genres",
    "fetch_movies_by_titles",
    "get_all_fallback_movies",
    "build_watch_links",
]
