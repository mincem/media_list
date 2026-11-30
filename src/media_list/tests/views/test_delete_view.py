from django.test import TestCase
from django.urls import reverse

from ..data_fetchers.test_baka_sources import SHINGEKI_CODE, MockBakaApiRetriever
from ..data_fetchers.test_external_movie_fetcher import MockTMDBClient
from ..data_fetchers.test_refresh import CoverRetriever, TempMediaMixin, file_exists
from ...data_fetchers import ExternalMangaFetcher, ExternalMovieFetcher
from ...data_fetchers.baka_sources import BakaApiSource
from ...models import BakaSeries, IMDBMovie, MangaSeries, Movie


class DeleteViewTests(TempMediaMixin, TestCase):
    def setUp(self):
        super().setUp()
        self.manga = MangaSeries.objects.create(title="Attack on Titan", interest=50, baka_id=SHINGEKI_CODE)

    def fetch_info(self):
        with self.captureOnCommitCallbacks(execute=True):
            return ExternalMangaFetcher(
                self.manga, source=BakaApiSource(MockBakaApiRetriever()), image_retriever_class=CoverRetriever,
            ).fetch()

    def delete(self, item, category="manga"):
        with self.captureOnCommitCallbacks(execute=True):
            response = self.client.post(reverse(f"categories:{category}:delete", kwargs={"pk": item.pk}))
        self.assertEqual(302, response.status_code)
        self.assertFalse(type(item).objects.filter(pk=item.pk).exists())

    def test_deletes_the_info_and_its_cover(self):
        info = self.fetch_info()
        image_name, storage = info.image.name, info.image.storage
        self.delete(self.manga)
        self.assertFalse(BakaSeries.objects.exists())
        self.assertFalse(file_exists(storage, image_name))

    def test_keeps_info_used_by_another_item(self):
        info = self.fetch_info()
        MangaSeries.objects.create(title="Duplicate", interest=50, baka_id=SHINGEKI_CODE, baka_info=info)
        self.delete(self.manga)
        info.refresh_from_db()
        self.assertTrue(file_exists(info.image))

    def test_item_without_info(self):
        self.delete(self.manga)

    def test_item_with_info_but_no_external_id(self):
        self.fetch_info()
        self.manga.baka_id = None
        self.manga.save()
        self.delete(self.manga)
        self.assertFalse(BakaSeries.objects.exists())

    def test_deletes_movie_info(self):
        movie = Movie.objects.create(title="Memento", interest=50, imdb_id=209144)
        with self.captureOnCommitCallbacks(execute=True):
            ExternalMovieFetcher(movie, tmdb_client=MockTMDBClient(), image_retriever_class=CoverRetriever).fetch()
        self.delete(movie, category="movie")
        self.assertFalse(IMDBMovie.objects.exists())
