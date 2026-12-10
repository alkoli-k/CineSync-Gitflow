#Репозиторий свайпов и матчей.

import json
import aiosqlite
from ..config import DB_PATH


async def save_swipe(room_name: str, username: str, movie_id: int, liked: bool) -> None:
    #Сохраняет свайп пользователя.
    async with aiosqlite.connect(DB_PATH) as conn:
        await conn.execute(
            "INSERT INTO swipes (room_name, username, movie_id, liked) VALUES (?, ?, ?, ?)",
            (room_name, username, int(movie_id), 1 if liked else 0),
        )
        await conn.commit()


async def save_match(room_name: str, movie_id: int, users: list[str]) -> None:
    #Сохраняет совпадение (матч).
    async with aiosqlite.connect(DB_PATH) as conn:
        await conn.execute(
            "INSERT INTO matches (room_name, movie_id, users) VALUES (?, ?, ?)",
            (room_name, int(movie_id), json.dumps(users, ensure_ascii=False)),
        )
        await conn.commit()


async def get_user_matches(username: str) -> list[dict]:
    #Возвращает историю матчей пользователя (последние 30).
    async with aiosqlite.connect(DB_PATH) as conn:
        cur = await conn.execute("""
            SELECT m.room_name, m.matched_at, m.users, mv.title, mv.year, mv.rating
            FROM matches m
            LEFT JOIN movies mv ON m.movie_id = mv.kp_id
            ORDER BY m.id DESC
            LIMIT 30
        """)
        rows = await cur.fetchall()

    history = []
    for room_name, matched_at, users_json, title, year, rating in rows:
        users_list = json.loads(users_json or "[]")
        if username in users_list or not username:
            history.append({
                "room_name": room_name,
                "title": title or "Фильм",
                "year": year or 0,
                "rating": rating or 0.0,
                "users": users_list,
                "matched_at": matched_at,
            })
    return history