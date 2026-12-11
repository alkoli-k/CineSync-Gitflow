import asyncio
import ssl

import aiohttp
import certifi

from .config import KP_API_KEY, KP_DEV_BASE, GENRE_TO_KP_DEV
from .fallback import get_all_fallback_movies
from .formatter import _format_kp_dev_doc, _format_movie_fields#отз и поля ф


async def _fetch_movie_batch(
    genres: list[str], min_year: int, limit: int, *, include_reviews: bool
) -> list[dict]:
    if not KP_API_KEY:
        return []

    headers = {"X-API-KEY": KP_API_KEY, "Accept": "application/json"}#заголовок запр
    params: list[tuple[str, str]] = [
        ("limit", str(limit)),
        ("type", "movie"),
        ("rating.kp", "6.2-10"),
        ("sortField", "votes.kp"),
        ("sortType", "-1"),
        ("notNullFields", "description"),
        ("notNullFields", "poster.url"),
    ]
    if min_year > 1900:
        params.append(("year", f"{min_year}-2026"))
    for genre in genres[:2]:
        mapped = GENRE_TO_KP_DEV.get(genre)
        if mapped:
            params.append(("genres.name", mapped))

    try:#отправка запроса
        ssl_context = ssl.create_default_context(cafile=certifi.where())
        connector = aiohttp.TCPConnector(ssl=ssl_context)
        timeout = aiohttp.ClientTimeout(total=12)
        async with aiohttp.ClientSession(connector=connector, timeout=timeout) as session:
            async with session.get(f"{KP_DEV_BASE}/movie", headers=headers, params=params) as resp:
                if resp.status != 200:
                    return []
                data = await resp.json()

            docs_with_ids = [doc for doc in (data.get("docs") or []) if doc.get("id")]# начало сборки карточки
            if include_reviews:
                return await asyncio.gather(*(
                    _format_kp_dev_doc(session, doc, headers) for doc in docs_with_ids
                ))
            return [_format_movie_fields(doc) for doc in docs_with_ids]
    except Exception as exc:
        print(f"[API] Ошибка запроса фильмов: {exc}")
        return []


async def fetch_movies_from_kp(#передает жанр лимит и мин год в бэнч
    genres: list[str] | None = None, min_year: int = 0, limit: int = 20
) -> list[dict]:
    return await _fetch_movie_batch(genres or [], min_year, limit, include_reviews=False)

# соб карт
async def fetch_movies_by_genres(selected_genres: list[str], limit: int = 6) -> list[dict]:
    movies = await _fetch_movie_batch(selected_genres, 0, limit, include_reviews=True)
    if movies:
        return movies

    # лок если нет онл
    all_movies = get_all_fallback_movies()
    if not selected_genres:
        return all_movies[:limit]

    wanted = {g.lower() for g in selected_genres}
    filtered = [m for m in all_movies if wanted & {g.lower() for g in m["genres"]}]
    return (filtered if filtered else all_movies)[:limit]


async def fetch_movies_by_titles(titles: list[str]) -> list[dict]:
    if KP_API_KEY:
        headers = {"X-API-KEY": KP_API_KEY, "Accept": "application/json"}
        try:
            ssl_context = ssl.create_default_context(cafile=certifi.where())
            connector = aiohttp.TCPConnector(ssl=ssl_context)
            timeout = aiohttp.ClientTimeout(total=20)
            async with aiohttp.ClientSession(connector=connector, timeout=timeout) as session:
                async def search_one(title: str):
                    async with session.get(
                        f"{KP_DEV_BASE}/movie/search",
                        headers=headers,
                        params={"query": title, "limit": 1},
                    ) as resp:
                        if resp.status == 200:
                            data = await resp.json()
                            docs = data.get("docs", [])
                            if docs:
                                return await _format_kp_dev_doc(session, docs[0], headers)
                    return None

                results = await asyncio.gather(*(search_one(t) for t in titles[:6]))
                movies = [m for m in results if m is not None]
                if movies:
                    print(f"[API] Kinopoisk.dev нашел {len(movies)} фильмов по списку ИИ.")
                    return movies
        except Exception as e:
            print(f"[API] Ошибка поиска по названиям в Kinopoisk.dev: {e}")

    # Локальный поиск
    all_movies = get_all_fallback_movies()
    by_title = {m["title"].lower(): m for m in all_movies}
    result = [by_title[t.lower()] for t in titles if t.lower() in by_title]
    return result if result else all_movies[:6]
