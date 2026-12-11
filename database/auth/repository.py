import json
import aiosqlite
from database.auth.security import hash_password
from database.config import DB_PATH

async def register_user(
    username: str, password: str, fav_genres: list, fav_movies: str
) -> tuple[bool, dict | str]:
    username = username.strip()
    if len(username) < 2 or len(password) < 4:
        return False, "Логин от 2 символов, пароль от 4 символов."

    pwd_hash, salt_hex = hash_password(password)
    try:
        async with aiosqlite.connect(DB_PATH) as db:
            await db.execute(
                """
                INSERT INTO users (username, password_hash, salt, fav_genres, fav_movies)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    username,
                    pwd_hash,
                    salt_hex,
                    json.dumps(fav_genres, ensure_ascii=False),
                    fav_movies.strip(),
                ),
            )
            await db.commit()
        return True, {
            "username": username,
            "fav_genres": fav_genres,
            "fav_movies": fav_movies.strip(),
        }
    except aiosqlite.IntegrityError:
        return False, "Пользователь с таким логином уже существует."


async def login_user(username: str, password: str) -> tuple[bool, dict | str]:
    username = username.strip()
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "SELECT username, password_hash, salt, fav_genres, fav_movies FROM users WHERE username = ?",
            (username,),
        )
        row = await cursor.fetchone()

    if not row:
        return False, "Пользователь не найден."

    db_username, db_hash, salt_hex, fav_genres_raw, fav_movies = row
    check_hash, _ = hash_password(password, bytes.fromhex(salt_hex))
    if check_hash != db_hash:
        return False, "Неверный пароль."

    return True, {
        "username": db_username,
        "fav_genres": json.loads(fav_genres_raw or "[]"),
        "fav_movies": fav_movies or "",
    }