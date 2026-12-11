"""Регистрация и аутентификация пользователей."""

import hashlib #тандартный модуль криптографического хеширования.
import json #модуль для перевода списков Python в строки JSON (json.dumps) и обратно (json.loads).
import os # спользуется здесь для генерации криптографически стойких случайных байтов (os.urandom).
import aiosqlite
from ..config import DB_PATH # две точки .. означают выход на один уровень вверх из папки auth/ в корневую папку пакета, чтобы импортировать DB_PATH из config.py.


def _hash_password(password: str, salt: bytes) -> str: #Ведущее подчёркивание _ в имени указывает, что функция внутренняя и предназначена только для использования внутри этого модуля.
    """Хеширует пароль через PBKDF2-HMAC-SHA256."""
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"), #преобразует строку пароля в байты (обязательное требование функции pbkdf2_hmac).
        salt,
        100_000 #ычисляет ключ по стандарту PBKDF2 на базе SHA-256 с солью salt 100_000 итерациями (большое число итераций делает подбор пароля перебором крайне медленным).
    ).hex() #переводит байтовый результат в удобную шестнадцатеричную строку


async def register_user(username: str, password: str, favorite_genres: list[str]) -> tuple[bool, str]:
    """Регистрирует нового пользователя."""
    username = username.strip()
    if len(username) < 2:
        return False, "Логин должен содержать минимум 2 символа."
    if len(password) < 3:
        return False, "Пароль должен содержать минимум 3 символа."

    salt = os.urandom(16) #создаёт уникальную 16-байтную соль для нового пользователя.
    pw_hash = _hash_password(password, salt) #получает хеш пароля с этой солью.

    try:
        async with aiosqlite.connect(DB_PATH) as conn:
            await conn.execute(
                "INSERT INTO users (username, password_hash, salt, favorite_genres) VALUES (?, ?, ?, ?)",
                (username, pw_hash, salt.hex(), json.dumps(favorite_genres, ensure_ascii=False)),
            )
            await conn.commit()
        return True, "OK"
    except aiosqlite.IntegrityError: #перехватывает ошибку нарушения уникальности (UNIQUE) в SQLite, если такой username уже занят
        return False, "Пользователь с таким логином уже существует."


async def authenticate_user(username: str, password: str) -> tuple[bool, dict | str]:
    """Проверяет логин и пароль."""
    username = username.strip()
    async with aiosqlite.connect(DB_PATH) as conn:
        cur = await conn.execute(
            "SELECT username, password_hash, salt, favorite_genres FROM users WHERE username = ?",
            (username,),
        )#ыполняет запрос на поиск пользователя и получает объект курсора cur.
        row = await cur.fetchone() #асинхронно извлекает одну найденную строку из результата запроса (или None, если пользователь не найден).

    if not row:
        return False, "Неверный логин или пароль."

    db_user, db_hash, salt_hex, genres_json = row #распаковывает поля строки в отдельные переменные.
    if _hash_password(password, bytes.fromhex(salt_hex)) != db_hash:
        return False, "Неверный логин или пароль."

    return True, {
        "username": db_user,
        "favorite_genres": json.loads(genres_json or "[]"),
    }
"""bytes.fromhex(salt_hex) — восстанавливает байты соли из
шестнадцатеричной строки, заново хеширует введённый пароль и сравнивает с
db_hash."""