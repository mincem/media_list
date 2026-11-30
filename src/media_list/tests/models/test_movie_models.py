from django.test import TestCase

from ...models import IMDBMovie, Movie


class MovieTests(TestCase):
    def test_external_id_is_the_imdb_number(self):
        movie = Movie(title="Memento", interest=50)
        movie.external_id = "209144"
        self.assertEqual(209144, movie.imdb_id)
        self.assertEqual(209144, movie.external_id)

    def test_external_url_uses_the_imdb_tag(self):
        self.assertEqual("https://www.imdb.com/title/tt0034583/", Movie(imdb_id=34583).external_url())
        self.assertEqual("https://www.imdb.com/title/tt10872600/", Movie(imdb_id=10872600).external_url())

    def test_external_url_without_id(self):
        self.assertIsNone(Movie().external_url())

    def test_external_info(self):
        info = IMDBMovie(imdb_id=209144, title="Memento", original_title="Memento", rating=8.4)
        movie = Movie(title="Memento", interest=50)
        movie.external_info = info
        self.assertIs(info, movie.imdb_info)
        self.assertEqual(209144, movie.external_info.external_id)
