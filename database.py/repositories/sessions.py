"""Сессии совместного просмотра."""

from __future__ import annotations

from typing import Any, List

import aiosqlite

from database.config import DB_PATH


async def log_watch_session(
    room_code: str,
    movie_title: str,
    status: str = "watching",
) -> int:
    """Создаёт сессию просмотра. Возвращает id."""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            """
            INSERT INTO watch_sessions (room_code, movie_title, status)
            VALUES (?, ?, ?)
            """,
            (room_code, movie_title, status),
        )
        await db.commit()
        return cursor.lastrowid


async def update_session_status(session_id: int, status: str) -> bool:
    """
    Обновляет статус сессии (watching / finished / cancelled).

    Returns:
        True — обновлено, False — сессия не найдена.
    """
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            """
            UPDATE watch_sessions
            SET status = ?
            WHERE id = ?
            """,
            (status, session_id),
        )
        await db.commit()
        return cursor.rowcount > 0


async def get_room_sessions(room_code: str) -> List[dict[str, Any]]:
    """Возвращает все сессии комнаты (от новых к старым)."""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            """
            SELECT id, room_code, movie_title, started_at, status
            FROM watch_sessions
            WHERE room_code = ?
            ORDER BY started_at DESC
            """,
            (room_code,),
        )
        rows = await cursor.fetchall()
        return [dict(row) for row in rows]