import aiohttp
import re

from .config import KP_DEV_BASE, REVIEW_TYPE_MAP

async def _fetch_reviews(session: aiohttp.ClientSession, kp_id: int, headers: dict) -> list[dict]:
    try:
        async with session.get(
            f"{KP_DEV_BASE}/review",
            headers=headers,
            params={"movieId": kp_id, "limit": 2},
        ) as resp:
            if resp.status == 200:
                data = await resp.json()
                reviews = []
                for rev in data.get("docs", []):
                    text = (rev.get("review") or "").strip()
                    text = re.sub(r"<[^>]+>", "", text)  # Убираем HTML-теги, если попадутся
                    if len(text) > 260:
                        text = text[:260] + "..."
                    if text:
                        reviews.append({
                            "author": rev.get("author") or "Зритель",
                            "type": REVIEW_TYPE_MAP.get(rev.get("type", ""), "NEUTRAL"),
                            "text": text,
                        })
                if reviews:
                    return reviews
    except Exception as e:
        print(f"[API] Не удалось загрузить отзывы для {kp_id}: {e}")

    return [{"author": "Кинопоиск", "type": "NEUTRAL", "text": "Отзывов пока немного, станьте первыми!"}]


