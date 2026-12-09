import re
import urllib.parse


# формирование ссылок на фильмы
def build_watch_links(title: str, kp_id: int | None = None) -> list[dict]:
    q = urllib.parse.quote(title)
    kp_url = f"https://www.kinopoisk.ru/film/{kp_id}/" if kp_id else f"https://www.kinopoisk.ru/index.php?kp_query={q}"

    return [
        {"name": "Кинопоиск", "url": kp_url},
        {"name": "Okko", "url": f"https://okko.tv/search/{q}"},
        {"name": "Иви", "url": f"https://www.ivi.ru/search/?q={q}"},
    ]


# получение идентификатора видео YouTube
def _extract_youtube_id(url: str) -> str:
    if not url:
        return ""

    patterns = [
        r"youtube\.com/embed/([a-zA-Z0-9_-]{11})",
        r"youtube\.com/watch\?v=([a-zA-Z0-9_-]{11})",
        r"youtu\.be/([a-zA-Z0-9_-]{11})",
    ]

    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)

    return ""