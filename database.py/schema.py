"""
Схема базы данных.
Содержит функцию init_db(), которая вызывается один раз при старте.
"""

import aiosqlite
from .config import DB_PATH


async def init_db() -> None:
    """Создаёт все необходимые таблицы."""
    async with aiosqlite.connect(DB_PATH) as conn:
        # Пользователи
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                favorite_genres TEXT DEFAULT '[]',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Фильмы
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS movies (
                kp_id INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                year INTEGER DEFAULT 0,
                genres TEXT DEFAULT '[]',
                rating REAL DEFAULT 0.0,
                poster TEXT DEFAULT '',
                description TEXT DEFAULT '',
                trailer_id TEXT DEFAULT '',
                watch_links TEXT DEFAULT '[]'
            )
        """)

        # Отзывы
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS reviews (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                kp_id INTEGER NOT NULL,
                author TEXT DEFAULT '',
                type TEXT DEFAULT 'POSITIVE',
                text TEXT NOT NULL
            )
        """)

        # Свайпы
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS swipes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                room_name TEXT NOT NULL,
                username TEXT NOT NULL,
                movie_id INTEGER NOT NULL,
                liked INTEGER NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Матчи
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS matches (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                room_name TEXT NOT NULL,
                movie_id INTEGER NOT NULL,
                users TEXT DEFAULT '[]',
                matched_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

        await conn.commit()
    print("[БД] SQLite база данных инициализирована.")