import asyncio
import unittest
from unittest.mock import MagicMock, patch

from . import fetch_movies_from_kp, fetch_reviews_from_kp, movies, reviews
from .fallback import get_all_fallback_movies
from .links import build_watch_links


class TestAPI(unittest.TestCase):

    def test_fallback(self):
        catalog = get_all_fallback_movies()
        ids = [movie["kp_id"] for movie in catalog]
        self.assertEqual(len(catalog), 6)
        self.assertEqual(len(set(ids)), len(ids))
        self.assertTrue(all(isinstance(kp_id, int) for kp_id in ids))

    def test_links(self):
        links = build_watch_links("Интерстеллар")
        self.assertEqual([link["name"] for link in links], ["Иви", "Okko", "Rutube"])
        with_id = build_watch_links("Интерстеллар", 258687)
        self.assertEqual(len(with_id), 4)
        self.assertEqual(with_id[0]["url"], "https://www.kinopoisk.ru/film/258687/")

    @patch.object(movies, "KP_API_KEY", "")
    def test_movies_from_kp_without_key(self):
        self.assertEqual(asyncio.run(fetch_movies_from_kp()), [])

    @patch.object(movies, "KP_API_KEY", "test")
    @patch.object(movies.aiohttp, "ClientSession")
    def test_movies_from_kp_filters_and_formats(self, session_class):
        session = session_class.return_value.__aenter__.return_value
        session.get = MagicMock()
        response = session.get.return_value.__aenter__.return_value
        response.status = 200
        response.json.return_value = {
            "docs": [{}, {"id": "258687", "year": "2014", "name": "Интерстеллар"}]
        }

        result = asyncio.run(fetch_movies_from_kp(["Драма", "Хоррор", "Боевик"], 2010, 5))

        session.get.assert_called_once()
        params = session.get.call_args.kwargs["params"]
        self.assertIn(("year", "2010-2026"), params)
        self.assertIn(("rating.kp", "6.2-10"), params)
        self.assertEqual([value for key, value in params if key == "genres.name"], ["драма", "ужасы"])
        self.assertEqual(len(result), 1)
        self.assertEqual((result[0]["kp_id"], result[0]["year"]), (258687, 2014))
        self.assertNotIn("reviews", result[0])

    @patch.object(reviews, "KP_API_KEY", "")
    def test_reviews_without_key(self):
        result = asyncio.run(fetch_reviews_from_kp(258687))
        self.assertEqual([item["type"] for item in result], ["POSITIVE", "POSITIVE", "NEGATIVE"])

    @patch.object(reviews, "KP_API_KEY", "test")
    @patch.object(reviews.aiohttp, "ClientSession")
    def test_reviews_keep_positive_when_negative_request_fails(self, session_class):
        session = session_class.return_value.__aenter__.return_value
        positive_response = MagicMock()
        response = positive_response.__aenter__.return_value
        response.status = 200
        response.json.return_value = {"docs": [{"title": " <b>Хороший фильм</b> "}]}
        session.get = MagicMock(side_effect=[positive_response, OSError("Сеть недоступна")])

        result = asyncio.run(fetch_reviews_from_kp(258687))

        self.assertEqual(
            [call.kwargs["params"] for call in session.get.call_args_list],
            [
                {"movieId": 258687, "type": "Позитивный", "limit": 2},
                {"movieId": 258687, "type": "Негативный", "limit": 1},
            ],
        )
        self.assertEqual(result, [{"author": "Зритель", "type": "POSITIVE", "text": "Хороший фильм"}])

    @patch.object(movies, "KP_API_KEY", "")
    def test_genres(self):
        result = asyncio.run(
            movies.fetch_movies_by_genres(["Хоррор"])
        )
        self.assertTrue(result)
        self.assertTrue(
            all("Хоррор" in m["genres"] for m in result)
        )

    @patch.object(movies, "KP_API_KEY", "")
    def test_titles(self):
        result = asyncio.run(
            movies.fetch_movies_by_titles(["Интерстеллар"])
        )
        self.assertEqual(result[0]["title"], "Интерстеллар")


if __name__ == "__main__":
    unittest.main()
