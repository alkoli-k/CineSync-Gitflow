import asyncio
import re
import ssl

import aiohttp
import certifi

from .config import KP_API_KEY, KP_DEV_BASE, REVIEW_TYPE_MAP

#обработка 1 отзыва
def _format_review(rev: dict, max_length: int, review_type: str | None) -> dict | None:#словарь 1 отз
    raw_text = rev.get("review") or (rev.get("title") if review_type else "") or ""
    text = re.sub(r"<[^>]+>", "", raw_text).strip()#зачист
    if not text:
        return None
    if len(text) > max_length:
        text = text[:max_length] + "..."
    return {
        "author": rev.get("author") or "Зритель",
        "type": review_type or REVIEW_TYPE_MAP.get(rev.get("type", ""), "NEUTRAL"),
        "text": text,
    }


async def _request_reviews(#обработка отзыва по типу из кп
    session: aiohttp.ClientSession,
    headers: dict,
    params: dict,
    max_length: int,
    review_type: str | None = None,
) -> list[dict]:
    async with session.get(f"{KP_DEV_BASE}/review", headers=headers, params=params)#оправляет зап с клч и парам  
    as resp:
        if resp.status != 200:
            return []
        data = await resp.json()
        reviews = []
        for rev in data.get("docs") or []:#да словарь под док сп отзыв
            review = _format_review(rev, max_length, review_type)
            if review:
                reviews.append(review)
        return reviews

#загр до 2х отзывов для 1 ф
async def _fetch_reviews(session: aiohttp.ClientSession, kp_id: int, headers: dict) -> list[dict]:
    try:
        reviews = await _request_reviews(session, headers, {"movieId": kp_id, "limit": 2}, 260)
        if reviews:
            return reviews
    except Exception as exc:
        print(f"[API] Не удалось загрузить отзывы для {kp_id}: {exc}")

    return [{"author": "Кинопоиск", "type": "NEUTRAL", "text": "Отзывов пока немного, станьте первыми!"}]


async def fetch_reviews_from_kp(kp_id: int) -> list[dict]:#отдельная загрузка по id
    headers = {"X-API-KEY": KP_API_KEY, "Accept": "application/json"}

    async def fetch_by_type(
        session: aiohttp.ClientSession, kp_type: str, review_type: str, limit: int
    ) -> list[dict]:
        try:
            params = {"movieId": int(kp_id), "type": kp_type, "limit": limit}
            return await _request_reviews(session, headers, params, 230, review_type)
        except Exception as exc:
            print(f"[API] Не удалось загрузить отзывы для {kp_id} ({kp_type}): {exc}")
            return []

    if KP_API_KEY:
        try:
            ssl_context = ssl.create_default_context(cafile=certifi.where())
            connector = aiohttp.TCPConnector(ssl=ssl_context)
            timeout = aiohttp.ClientTimeout(total=10)
            async with aiohttp.ClientSession(connector=connector, timeout=timeout) as session:
                positive, negative = await asyncio.gather(
                    fetch_by_type(session, "Позитивный", "POSITIVE", 2),
                    fetch_by_type(session, "Негативный", "NEGATIVE", 1),
                )
                combined = positive[:2] + negative[:1]
                if combined:
                    return combined
        except Exception as exc:
            print(f"[API] Ошибка запроса отзывов: {exc}")

    return [
        {"author": "Зритель КП", "type": "POSITIVE", "text": "Отличная постановка и сильная актёрская игра."},
        {"author": "Киноман", "type": "POSITIVE", "text": "Хороший темп повествования, фильм стоит потраченного вечера."},
        {"author": "Критик", "type": "NEGATIVE", "text": "Местами сюжет провисает, концовка может показаться затянутой."},
    ]
