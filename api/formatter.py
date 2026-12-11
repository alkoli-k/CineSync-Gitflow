import urllib.parse

import aiohttp

from .links import build_watch_links, _extract_youtube_id
from .reviews import _fetch_reviews


def _format_movie_fields(doc: dict) -> dict:
    raw_id = doc.get("id")
    kp_id = int(raw_id) if raw_id else None
    title = doc.get("name") or doc.get("alternativeName") or "Без названия"
    year = int(doc.get("year") or 0)
    genres = [g.get("name", "").capitalize() for g in (doc.get("genres") or []) if g.get("name")]

    rating_obj = doc.get("rating") or {}
    rating = round(float(rating_obj.get("kp") or rating_obj.get("imdb") or 7.0), 1)

    poster_obj = doc.get("poster") or {}
    poster = poster_obj.get("previewUrl") or poster_obj.get("url") or ""

    description = doc.get("description") or doc.get("shortDescription") or "Описание отсутствует."

    # Трейлер с YouTube
    trailer_id = ""
    videos = (doc.get("videos") or {}).get("trailers") or []#словарь с видео внутри список с трейлерами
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

    return {
        "kp_id": kp_id,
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
        "watch_links": build_watch_links(title, kp_id),
    }


async def _format_kp_dev_doc(
    session: aiohttp.ClientSession, doc: dict, headers: dict
) -> dict:
    movie = _format_movie_fields(doc)
    kp_id = movie["kp_id"]
    movie["reviews"] = await _fetch_reviews(session, kp_id, headers) if kp_id else []
    return movie
