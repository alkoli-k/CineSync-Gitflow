#Репозиторий отзывов.

import aiosqlite
from ..config import DB_PATH


async def get_reviews(kp_id: int) -> list[dict]:
    """Возвращает до 3 отзывов к фильму."""
    async with aiosqlite.connect(DB_PATH) as conn:
        cur = await conn.execute(
            "SELECT author, type, text FROM reviews WHERE kp_id = ? LIMIT 3",
            (int(kp_id),),
        )
        rows = await cur.fetchall()
    return [{"author": r[0], "type": r[1], "text": r[2]} for r in rows]


async def save_reviews(kp_id: int, reviews: list[dict]) -> None:
    """Полностью перезаписывает отзывы к фильму."""
    async with aiosqlite.connect(DB_PATH) as conn:
        await conn.execute("DELETE FROM reviews WHERE kp_id = ?", (int(kp_id),))
        for r in reviews:
            await conn.execute(
                "INSERT INTO reviews (kp_id, author, type, text) VALUES (?, ?, ?, ?)",
                (int(kp_id), r.get("author", "Зритель"), r.get("type", "POSITIVE"), r.get("text", "")),
            )
        await conn.commit()
"""get_reviews(kp_id: int) -> list[dict]:
Выполняет SELECT author, type, text FROM reviews WHERE kp_id
= ? LIMIT 3 и забирает строки через await cur.fetchall().
С помощью генератора списка [... for r in rows] преобразует
кортежи из БД в список словарей {"author": ...,
"type": ...,
"text": ...}.
save_reviews(kp_id: int, reviews: list[dict]) -> None:
Полностью обновляет отзывы фильма: удаляет старые (DELETE FROM
reviews WHERE kp_id = ?), записывает новые в цикле и фиксирует
изменения через await conn.commit()."""