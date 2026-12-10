#Репозиторий фильмов.

import json
import aiosqlite
from ..config import DB_PATH


async def save_movies_bulk(movies: list[dict]) -> None:
    """Массовое сохранение / обновление фильмов."""
    async with aiosqlite.connect(DB_PATH) as conn:
        for m in movies:
            await conn.execute(
                """
                INSERT OR REPLACE INTO movies
                (kp_id, title, year, genres, rating, poster, description, trailer_id, watch_links)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    int(m["kp_id"]),
                    m.get("title", "Без названия"),
                    int(m.get("year") or 0),
                    json.dumps(m.get("genres", []), ensure_ascii=False),
                    float(m.get("rating") or 0.0),
                    m.get("poster", ""),
                    m.get("description", ""),
                    m.get("trailer_id", ""),
                    json.dumps(m.get("watch_links", []), ensure_ascii=False),
                ),
            )
            if m.get("reviews"):
                await conn.execute("DELETE FROM reviews WHERE kp_id = ?", (int(m["kp_id"]),))
                for rev in m["reviews"]:
                    await conn.execute(
                        "INSERT INTO reviews (kp_id, author, type, text) VALUES (?, ?, ?, ?)",
                        (int(m["kp_id"]), rev.get("author", "Зритель"), rev.get("type", "POSITIVE"), rev.get("text", "")),
                    )
        await conn.commit()


async def get_movies_filtered(
    genres: list[str],
    mode: str = "OR",
    min_year: int = 0,
    exclude_ids: set[int] | None = None,
    limit: int = 15,
) -> list[dict]:
    """Возвращает фильмы, отфильтрованные по жанрам и году."""
    exclude_ids = exclude_ids or set()
    target = {g.lower() for g in genres if g}

    async with aiosqlite.connect(DB_PATH) as conn:
        cur = await conn.execute(
            "SELECT kp_id, title, year, genres, rating, poster, description, trailer_id, watch_links FROM movies ORDER BY rating DESC"
        )
        rows = await cur.fetchall()

    result = []
    for row in rows:
        kp_id, title, year, genres_json, rating, poster, desc, trailer_id, links_json = row
        if kp_id in exclude_ids:
            continue
        if min_year and int(year or 0) < min_year:
            continue

        m_genres = json.loads(genres_json or "[]")
        m_genres_low = {g.lower() for g in m_genres}

        if target:
            if mode == "AND" and not target.issubset(m_genres_low):
                continue
            if mode != "AND" and not (target & m_genres_low):
                continue

        result.append({
            "kp_id": kp_id,
            "title": title,
            "year": year,
            "genres": m_genres,
            "rating": rating,
            "poster": poster,
            "description": desc,
            "trailer_id": trailer_id,
            "watch_links": json.loads(links_json or "[]"),
        })
        if len(result) >= limit:
            break
    return result