from unittest import mock

import requests
from django.test import TestCase
from django.urls import reverse

from .. import fake_response
from .test_baka_sources import SHINGEKI_CODE, MockBakaApiRetriever
from .test_external_movie_fetcher import MockImageRetriever, MockTMDBClient
from ...data_fetchers import ExternalItemFetcher, ExternalItemFetchError, ExternalMangaFetcher, ExternalMovieFetcher
from ...data_fetchers.baka_sources import BakaApiSource
from ...integrations import TMDBClient
from ...models import BakaSeries, IMDBMovie, MangaSeries, Movie, MangaSource
from ...utils import ImageRetriever

COVER_URL = "https://cdn.mangaupdates.com/image/i424594.png"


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


class BrokenTMDBClient(MockTMDBClient):
    def movie(self, tmdb_id):
        raise KeyError("id")


class FetchErrorTests(TestCase):
    """Request and parsing errors reach the view as an ExternalItemFetchError (a 502 with its message)."""

    def setUp(self):
        self.movie = Movie.objects.create(title="Memento", imdb_id=209144, interest=50)
        self.manga = MangaSeries.objects.create(title="Attack on Titan", interest=50, baka_id=SHINGEKI_CODE)

    def fetch_movie(self, client):
        with self.assertLogs("media_list.data_fetchers.external_item_fetcher", level="WARNING"):
            with self.assertRaises(ExternalItemFetchError) as context:
                ExternalMovieFetcher(self.movie, tmdb_client=client, image_retriever_class=MockImageRetriever).fetch()
        return str(context.exception)

    def test_tmdb_http_error_shows_host_and_status(self):
        url = "https://api.themoviedb.org/3/find/tt0209144?external_source=imdb_id"
        with mock.patch("media_list.integrations.tmdb_client.requests.get", return_value=fake_response(url, 401)):
            message = self.fetch_movie(TMDBClient(access_token="SECRET"))
        self.assertEqual('Could not fetch the info for "Memento": api.themoviedb.org answered 401', message)
        self.assertNotIn("tt0209144", message)

    def test_tmdb_connection_error(self):
        request = requests.Request("GET", "https://api.themoviedb.org/3/find/tt0209144").prepare()
        error = requests.ConnectionError("down", request=request)
        with mock.patch("media_list.integrations.tmdb_client.requests.get", side_effect=error):
            message = self.fetch_movie(TMDBClient(access_token="SECRET"))
        self.assertEqual('Could not fetch the info for "Memento": ConnectionError from api.themoviedb.org', message)

    def test_unexpected_tmdb_response(self):
        message = self.fetch_movie(BrokenTMDBClient())
        self.assertEqual('Could not fetch the info for "Memento": KeyError', message)
        self.assertFalse(IMDBMovie.objects.exists())

    def fetch_manga_with_cover(self, cover_response):
        fetcher = ExternalMangaFetcher(
            self.manga, source=BakaApiSource(MockBakaApiRetriever()), image_retriever_class=ImageRetriever,
        )
        with mock.patch("media_list.utils.image_retriever.requests.get", return_value=cover_response):
            with self.assertLogs("media_list.data_fetchers.external_item_fetcher", level="WARNING"):
                with self.assertRaises(ExternalItemFetchError) as context:
                    fetcher.fetch()
        self.assertFalse(BakaSeries.objects.exists())
        return str(context.exception)

    def test_cover_download_error(self):
        message = self.fetch_manga_with_cover(fake_response(COVER_URL, 404))
        self.assertEqual('Could not fetch the info for "Attack on Titan": cdn.mangaupdates.com answered 404', message)

    def test_cover_that_is_not_an_image_shows_why(self):
        message = self.fetch_manga_with_cover(fake_response(COVER_URL, content=b"<html>", content_type="text/html"))
        self.assertEqual(
            'Could not fetch the info for "Attack on Titan": cdn.mangaupdates.com sent text/html instead of an image',
            message,
        )

    def test_other_errors_are_not_wrapped(self):
        class BuggyTMDBClient(MockTMDBClient):
            def movie(self, tmdb_id):
                raise AttributeError("bug")

        with self.assertRaises(AttributeError):
            ExternalMovieFetcher(self.movie, tmdb_client=BuggyTMDBClient()).fetch()

    def test_view_returns_the_message_as_a_502(self):
        url = "https://api.themoviedb.org/3/find/tt0209144"
        with mock.patch("media_list.integrations.tmdb_client.requests.get", return_value=fake_response(url, 503)):
            with self.assertLogs("media_list.data_fetchers.external_item_fetcher", level="WARNING"):
                response = self.client.post(reverse("categories:movie:get_external_item", kwargs={"pk": self.movie.pk}))
        self.assertEqual(502, response.status_code)
        self.assertEqual('Could not fetch the info for "Memento": api.themoviedb.org answered 503', response.text)
