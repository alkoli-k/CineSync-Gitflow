import aiosqlite
from database.config import DB_PATH

async def log_room(room_code: str, mode: str) -> None:
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO rooms (room_code, mode) VALUES (?, ?)",
            (room_code, mode),
        )
        await db.commit()