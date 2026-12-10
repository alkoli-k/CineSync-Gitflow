"""
Пакет database — слой работы с SQLite для CineSync.

Использование:
    from database import init_db, create_user, authenticate_user
    from database import log_room, save_match, get_room_matches, log_watch_session
"""

from database.schema import init_db
from database.auth import (
    authenticate_user,
    create_user,
    get_user_by_id,
    get_user_by_username,
    hash_password,
    verify_password,
)
from database.repositories import (
    get_room,
    get_room_matches,
    get_room_sessions,
    log_room,
    log_watch_session,
    save_match,
    update_session_status,
)

__all__ = [
    "init_db",
    "create_user",
    "authenticate_user",
    "get_user_by_id",
    "get_user_by_username",
    "hash_password",
    "verify_password",
    "log_room",
    "get_room",
    "save_match",
    "get_room_matches",
    "log_watch_session",
    "update_session_status",
    "get_room_sessions",
]