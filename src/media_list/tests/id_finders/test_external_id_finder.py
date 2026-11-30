from django.test import TestCase

from ...id_finders import BakaIDFinder, ExternalIDFinder, MovieIDFinder
from ...models import MangaSeries, MangaSource, Movie


class ForItemTests(TestCase):
    def test_picks_the_finder_for_the_item(self):
        self.assertIsInstance(ExternalIDFinder.for_item(MangaSeries(title="Some manga")), BakaIDFinder)
        self.assertIsInstance(ExternalIDFinder.for_item(Movie(title="Some movie")), MovieIDFinder)

    def test_item_without_finder_raises_a_clear_error(self):
        with self.assertRaisesMessage(TypeError, "No ExternalIDFinder subclass accepts MangaSource items"):
            ExternalIDFinder.for_item(MangaSource(name="Some source"))
