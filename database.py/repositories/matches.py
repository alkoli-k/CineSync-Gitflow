"""Работа с мэтчами (совпадениями по фильмам)."""

from __future__ import annotations

from typing import Any, List, Optional

import aiosqlite

from database.config import DB_PATH


async def save_match(
    room_code: str,
    movie_title: str,
    movie_year: Optional[int] = None,
) -> int:
    """Сохраняет мэтч. Возвращает id записи."""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            """
            INSERT INTO matches (room_code, movie_title, movie_year)
            VALUES (?, ?, ?)
            """,
            (room_code, movie_title, movie_year),
        )
        await db.commit()
        return cursor.lastrowid


async def get_room_matches(room_code: str) -> List[dict[str, Any]]:
    """Возвращает все мэтчи комнаты (от новых к старым)."""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            """
            SELECT id, room_code, movie_title, movie_year, timestamp
            FROM matches
            WHERE room_code = ?
            ORDER BY timestamp DESC
            """,
            (room_code,),
        )
        rows = await cursor.fetchall()
        return [dict(row) for row in rows]