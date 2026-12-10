"""
Репозиторий пользователей.

Содержит операции регистрации, аутентификации и получения данных пользователя.
Все функции асинхронные и работают через aiosqlite.
"""
"""
Операции с пользователями: регистрация, вход, получение данных.
"""

from __future__ import annotations

from typing import Any, Optional

import aiosqlite

from database.auth.security import hash_password, verify_password
from database.config import DB_PATH


async def create_user(username: str, password: str) -> Optional[int]:
    """
    Регистрирует пользователя.

    Returns:
        id нового пользователя или None, если имя уже занято.
    """
    password_hash, salt = hash_password(password)

    async with aiosqlite.connect(DB_PATH) as db:
        try:
            cursor = await db.execute(
                """
                INSERT INTO users (username, password_hash, salt)
                VALUES (?, ?, ?)
                """,
                (username, password_hash, salt),
            )
            await db.commit()
            return cursor.lastrowid
        except aiosqlite.IntegrityError:
            return None


async def authenticate_user(
    username: str,
    password: str,
) -> Optional[dict[str, Any]]:
    """
    Проверяет логин и пароль.

    Returns:
        dict с данными пользователя или None.
    """
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row

        cursor = await db.execute(
            (username,),
        )
        row = await cursor.fetchone()

        if row is None:
            return None

        if not verify_password(password, row["password_hash"], row["salt"]):
            return None

        return {
            "id": row["id"],
            "username": row["username"],
            "fav_genres": row["fav_genres"],
            "fav_movies": row["fav_movies"],
            "created_at": row["created_at"],
        }


async def get_user_by_id(user_id: int) -> Optional[dict[str, Any]]:
    """Возвращает пользователя по id."""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(,
            (user_id,),
        )
        row = await cursor.fetchone()
        return dict(row) if row else None


async def get_user_by_username(username: str) -> Optional[dict[str, Any]]:
    """Возвращает пользователя по имени."""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            """
            SELECT id, username, fav_genres, fav_movies, created_at
            FROM users
            WHERE username = ?
            """,
            (username,),
        )
        row = await cursor.fetchone()
        return dict(row) if row else None