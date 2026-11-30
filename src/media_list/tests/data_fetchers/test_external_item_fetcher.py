from django.test import TestCase

from ...data_fetchers import ExternalItemFetcher, ExternalItemFetchError, ExternalMangaFetcher, ExternalMovieFetcher
from ...models import MangaSeries, Movie, MangaSource


class ForItemTests(TestCase):
    def test_picks_the_fetcher_for_the_item(self):
        self.assertIsInstance(ExternalItemFetcher.for_item(MangaSeries(baka_id="aqw5kar")), ExternalMangaFetcher)
        self.assertIsInstance(ExternalItemFetcher.for_item(Movie(imdb_id=209144)), ExternalMovieFetcher)

    def test_item_without_fetcher_raises_a_clear_error(self):
        with self.assertRaisesMessage(TypeError, "No ExternalItemFetcher subclass accepts MangaSource items"):
            ExternalItemFetcher.for_item(MangaSource(name="Some source"))


class MissingIdTests(TestCase):
    def test_item_without_external_id_raises_a_fetch_error(self):
        with self.assertRaisesMessage(ExternalItemFetchError, '"Some manga" has no external ID yet'):
            ExternalMangaFetcher(MangaSeries(title="Some manga"))
