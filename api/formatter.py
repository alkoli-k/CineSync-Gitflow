import aiohttp
import urllib.parse

from .links import build_watch_links, _extract_youtube_id
from .reviews import _fetch_reviews

async def _format_kp_dev_doc(session: aiohttp.ClientSession, doc: dict, headers: dict) -> dict:
    kp_id = doc.get("id")
    title = doc.get("name") or doc.get("alternativeName") or "Без названия"
    year = doc.get("year") or 0
    genres = [g.get("name", "").capitalize() for g in doc.get("genres", []) if g.get("name")]

    rating_obj = doc.get("rating") or {}
    rating = round(float(rating_obj.get("kp") or rating_obj.get("imdb") or 7.0), 1)

    poster_obj = doc.get("poster") or {}
    poster = poster_obj.get("previewUrl") or poster_obj.get("url") or ""

    description = doc.get("description") or doc.get("shortDescription") or "Описание отсутствует."

    # Трейлер с YouTube
    trailer_id = ""
    videos = (doc.get("videos") or {}).get("trailers") or []
    for vid in videos:
        vid_id = _extract_youtube_id(vid.get("url", ""))
        if vid_id:
            trailer_id = vid_id
            break

    trailer_url = f"https://www.youtube.com/embed/{trailer_id}?enablejsapi=1" if trailer_id else ""
    trailer_watch_url = (
        f"https://www.youtube.com/watch?v={trailer_id}"
        if trailer_id
        else f"https://www.youtube.com/results?search_query={urllib.parse.quote(title + ' трейлер')}"
    )

    # Прямые площадки для просмотра из watchability + ссылка на сам Кинопоиск
    watch_links = []
    if kp_id:
        watch_links.append({"name": "Кинопоиск", "url": f"https://www.kinopoisk.ru/film/{kp_id}/"})

    watch_items = (doc.get("watchability") or {}).get("items") or []
    for item in watch_items[:3]:
        name = item.get("name")
        url = item.get("url")
        if name and url and name.lower() != "кинопоиск":
            watch_links.append({"name": name, "url": url})

    if len(watch_links) <= 1:
        watch_links = build_watch_links(title, kp_id)

    reviews = await _fetch_reviews(session, kp_id, headers) if kp_id else []

    return {
        "title": title,
        "year": year,
        "genres": genres,
        "genre": ", ".join(genres),
        "rating": rating,
        "poster": poster,
        "description": description,
        "trailer_id": trailer_id,
        "trailer_url": trailer_url,
        "trailer_watch_url": trailer_watch_url,
        "reviews": reviews,
        "watch_links": watch_links,
    }


