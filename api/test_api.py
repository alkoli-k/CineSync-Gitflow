import asyncio
import unittest
from unittest.mock import patch

from . import movies
from .fallback import get_all_fallback_movies
from .links import build_watch_links


class TestAPI(unittest.TestCase):

    def test_fallback(self):
        self.assertEqual(len(get_all_fallback_movies()), 12)

    def test_links(self):
        self.assertEqual(len(build_watch_links("Интерстеллар")), 3)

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
