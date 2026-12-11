import re
import urllib.parse


def build_watch_links(title: str, kp_id: int | None = None) -> list[dict]:
    query = urllib.parse.quote(title)#кодирует названия для поиск сс
    links = []
    if kp_id:
        links.append({
            "name": "Кинопоиск", 
            "url": f"https://www.kinopoisk.ru/film/{kp_id}/"})
    links.extend([
        {"name": "Иви", "url": f"https://www.ivi.ru/search/?q={query}"},
        {"name": "Okko", "url": f"https://okko.tv/search/{query}"},
        {"name": "Rutube", "url": f"https://rutube.ru/search/?query={query}"},
    ])
    return links


def _extract_youtube_id(url: str) -> str:
    match = re.search(r"(?:v=|youtu\.be/|embed/)([A-Za-z0-9_-]{11})", url or "")
    return match.group(1) if match else ""
