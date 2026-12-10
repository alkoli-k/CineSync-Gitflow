"""
Схема базы данных.
Содержит функцию init_db(), которая создаёт все необходимые таблицы,
Вызывается один раз при старте приложения.
Таблицы:
  users          — зарегистрированные пользователи
  rooms          — комнаты совместного выбора/просмотра
  matches        — фильмы, на которых участники «сошлись»
  watch_sessions — сессии совместного просмотра
"""
import aiosqlite # Подключаем асинхронную библиотеку для работы с SQLite
from database.config import DB_PATH # Берём путь к файлу базы данных из файла настроек

async def init_db() -> None: 
    async with aiosqlite.connect(DB_PATH) as db: # async with сам закроет соединение, даже если произойдёт ошибка, Пользователи: логин, хэш пароля, соль, предпочтения
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users ( 
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                fav_genres TEXT DEFAULT '[]',
                fav_movies TEXT DEFAULT '',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            ) 
        """) # --- users (из исходного schema.py)
        # password_hash и salt хранятся в hex-строках (см. auth/security.py)
        # fav_genres — JSON-строка со списком жанров, например '["comedy","drama"]'
        # fav_movies — произвольная строка с любимыми фильмами
        # Комнаты совместного выбора / просмотра
        await db.execute("""
            CREATE TABLE IF NOT EXISTS rooms (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                room_code TEXT NOT NULL, 
                mode TEXT DEFAULT 'genres',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """) # mode  — режим работы комнаты: "genres", "movies" и т.д.
        # room_code — короткий код, которым делятся участники (например "ABC123")
        await db.execute("""
            CREATE TABLE IF NOT EXISTS matches (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                room_code TEXT NOT NULL,
                movie_title TEXT NOT NULL,
                movie_year INTEGER,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """) #Мэтчи — фильмы, на которых участники комнаты сошлись
        # --- matches (из исходного schema.py)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS watch_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                room_code TEXT NOT NULL,
                movie_title TEXT NOT NULL,
                started_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                status TEXT DEFAULT 'watching'
            )
        """) # watch_sessions — Сессии совместного просмотра
        await db.commit() # Сохраняем все изменения в файл базы данных
    print("[БД] Таблицы инициализированы.") # Таблицы успешно созданы