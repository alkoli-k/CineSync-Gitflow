import aiosqlite
from database.config import DB_PATH

async def save_match(room_code: str, movie_title: str, movie_year: int = 0) -> None:
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO matches (room_code, movie_title, movie_year) VALUES (?, ?, ?)",
            (room_code, movie_title, movie_year),
        )
        await db.commit()
    print(f"[БД] Сохранен мэтч: {movie_title} в комнате {room_code}")

async def get_room_matches(room_code: str) -> list[dict]:
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "SELECT movie_title, movie_year, timestamp FROM matches WHERE room_code = ? ORDER BY id DESC LIMIT 20",
            (room_code,),
        )
        rows = await cursor.fetchall()
    return [{"title": r[0], "year": r[1], "timestamp": r[2]} for r in rows]