import asyncio
import aiohttp

from .config import KP_API_KEY, KP_DEV_BASE, GENRE_TO_KP_DEV
from .fallback import get_all_fallback_movies
from .formatter import _format_kp_dev_doc

async def fetch_movies_by_genres(selected_genres: list[str], limit: int = 6) -> list[dict]:
    if KP_API_KEY:
        headers = {"X-API-KEY": KP_API_KEY, "Accept": "application/json"}
        params = [
            ("limit", str(limit)),
            ("type", "movie"),
            ("rating.kp", "6.5-10"),
            ("sortField", "votes.kp"),
            ("sortType", "-1"),
            ("notNullFields", "poster.url"),
            ("notNullFields", "description"),
        ]
        # Передаем первый выбранный жанр для фильтрации
        for g in selected_genres:
            mapped = GENRE_TO_KP_DEV.get(g)
            if mapped:
                params.append(("genres.name", mapped))
                break

        try:
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=15)) as session:
                async with session.get(f"{KP_DEV_BASE}/movie", headers=headers, params=params) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        docs = data.get("docs", [])
                        if docs:
                            tasks = [_format_kp_dev_doc(session, doc, headers) for doc in docs]
                            movies = await asyncio.gather(*tasks)
                            print(f"[API] Kinopoisk.dev вернул {len(movies)} фильмов.")
                            return list(movies)
                    else:
                        print(f"[API] Kinopoisk.dev статус {resp.status}, переход на локальную базу.")
        except Exception as e:
            print(f"[API] Ошибка Kinopoisk.dev: {e}")

    # Локальный фоллбэк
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
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=20)) as session:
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