import aiosqlite
from database.config import DB_PATH

async def log_watch_session(room_code: str, movie_title: str) -> None:
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO watch_sessions (room_code, movie_title, status) VALUES (?, ?, 'watching')",
            (room_code, movie_title),
        )
        await db.commit()