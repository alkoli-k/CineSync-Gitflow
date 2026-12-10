"""Работа с комнатами."""

from __future__ import annotations

from typing import Any, Optional

import aiosqlite

from database.config import DB_PATH


async def log_room(room_code: str, mode: str = "genres") -> int:
    """Сохраняет комнату. Возвращает id записи."""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            (room_code, mode),
        )
        await db.commit()
        return cursor.lastrowid


async def get_room(room_code: str) -> Optional[dict[str, Any]]:
    """Возвращает комнату по коду или None."""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            (room_code,),
        )
        row = await cursor.fetchone()
        return dict(row) if row else None