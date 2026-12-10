"""Регистрация и аутентификация пользователей."""

import hashlib
import json
import os
import aiosqlite
from ..config import DB_PATH


def _hash_password(password: str, salt: bytes) -> str:
    """Хеширует пароль через PBKDF2-HMAC-SHA256."""
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        100_000
    ).hex()


async def register_user(username: str, password: str, favorite_genres: list[str]) -> tuple[bool, str]:
    """Регистрирует нового пользователя."""
    username = username.strip()
    if len(username) < 2:
        return False, "Логин должен содержать минимум 2 символа."
    if len(password) < 3:
        return False, "Пароль должен содержать минимум 3 символа."

    salt = os.urandom(16)
    pw_hash = _hash_password(password, salt)

    try:
        async with aiosqlite.connect(DB_PATH) as conn:
            await conn.execute(
                "INSERT INTO users (username, password_hash, salt, favorite_genres) VALUES (?, ?, ?, ?)",
                (username, pw_hash, salt.hex(), json.dumps(favorite_genres, ensure_ascii=False)),
            )
            await conn.commit()
        return True, "OK"
    except aiosqlite.IntegrityError:
        return False, "Пользователь с таким логином уже существует."


async def authenticate_user(username: str, password: str) -> tuple[bool, dict | str]:
    """Проверяет логин и пароль."""
    username = username.strip()
    async with aiosqlite.connect(DB_PATH) as conn:
        cur = await conn.execute(
            "SELECT username, password_hash, salt, favorite_genres FROM users WHERE username = ?",
            (username,),
        )
        row = await cur.fetchone()

    if not row:
        return False, "Неверный логин или пароль."

    db_user, db_hash, salt_hex, genres_json = row
    if _hash_password(password, bytes.fromhex(salt_hex)) != db_hash:
        return False, "Неверный логин или пароль."

    return True, {
        "username": db_user,
        "favorite_genres": json.loads(genres_json or "[]"),
    }