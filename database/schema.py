"""
Схема базы данных.
Содержит функцию init_db(), которая вызывается один раз при старте.
"""

import aiosqlite #import aiosqlite — импортирует библиотеку для асинхронной работы с SQLite
from .config import DB_PATH #относительный импорт (точка . означает «из текущей папки») константы DB_PATH из соседнего файла config.py.


async def init_db() -> None: #объявляет асинхронную функцию, которая ничего не возвращает (None).
    """Создаёт все необходимые таблицы."""
    async with aiosqlite.connect(DB_PATH) as conn: #синхронный контекстный менеджер: открывает соединение с файлом БД и гарантированно закрывает его после выхода из блока async with, даже если внутри произойдёт ошибка.
        await conn.execute("BEGIN IMMEDIATE")

        async with conn.execute("PRAGMA table_info(users)") as cursor:
            user_columns = {row[1] for row in await cursor.fetchall()}
        if "fav_genres" in user_columns and "favorite_genres" not in user_columns:
            await conn.execute("ALTER TABLE users RENAME COLUMN fav_genres TO favorite_genres")

        async with conn.execute("PRAGMA table_info(matches)") as cursor:
            match_columns = {row[1] for row in await cursor.fetchall()}
        if "room_code" in match_columns:
            # Старые матчи хранят название фильма и не имеют идентификатора Кинопоиска.
            await conn.execute("ALTER TABLE matches RENAME TO legacy_matches")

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

        await conn.commit() #фиксирует транзакцию (окончательно записывает созданные таблицы в файл на диске).
    print("[БД] SQLite база данных инициализирована.")