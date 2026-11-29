from django.db import connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext

from ...models import BakaSeries, IMDBMovie, MangaPerson, MangaSeries, MangaSource, Movie, VideoSource


class CollectionQueryCountTests(TestCase):
    """List and grid pages must run the same number of queries however many rows they show."""

    def create_manga(self, index):
        author = MangaPerson.objects.create(name=f"Author {index}")
        artist = MangaPerson.objects.create(name=f"Artist {index}")
        baka_info = BakaSeries.objects.create(baka_id=f"id{index}", title=f"Series {index}", year=2000)
        baka_info.authors.add(author)
        baka_info.artists.add(artist, author)
        MangaSeries.objects.create(
            title=f"Series {index}", interest=50, volumes=3, baka_info=baka_info,
            source=MangaSource.objects.create(name=f"Source {index}"),
        )

    def create_movie(self, index):
        imdb_info = IMDBMovie.objects.create(imdb_id=index, title=f"Movie {index}", original_title="", rating=7)
        Movie.objects.create(
            title=f"Movie {index}", interest=50, imdb_info=imdb_info,
            source=VideoSource.objects.create(name=f"Source {index}"),
        )

    def count_queries(self, path):
        with CaptureQueriesContext(connection) as context:
            response = self.client.get(path)
        self.assertEqual(200, response.status_code)
        return len(context)

    def assert_constant_query_count(self, path, create_item):
        create_item(0)
        queries_with_one_row = self.count_queries(path)
        for index in range(1, 5):
            create_item(index)
        self.assertEqual(queries_with_one_row, self.count_queries(path))

    def test_manga_list(self):
        self.assert_constant_query_count("/categories/manga/", self.create_manga)

    def test_manga_grid(self):
        self.assert_constant_query_count("/categories/manga/grid/", self.create_manga)

    def test_movie_list(self):
        self.assert_constant_query_count("/categories/movie/", self.create_movie)

    def test_movie_grid(self):
        self.assert_constant_query_count("/categories/movie/grid/", self.create_movie)
