from unittest import mock

import requests
from django.test import TestCase
from django.urls import reverse

from .. import fake_response
from ...id_finders import BakaIDFinder, BakaSearchException, ExternalIDFinder, ExternalIDFindError, MovieIDFinder
from ...id_finders.baka_id_finder import BakaSearchRetriever
from ...integrations import TMDBClient
from ...models import MangaSeries, MangaSource, Movie

SEARCH_URL = "https://api.mangaupdates.com/v1/series/search"


class ForItemTests(TestCase):
    def test_picks_the_finder_for_the_item(self):
        self.assertIsInstance(ExternalIDFinder.for_item(MangaSeries(title="Some manga")), BakaIDFinder)
        self.assertIsInstance(ExternalIDFinder.for_item(Movie(title="Some movie")), MovieIDFinder)

    def test_item_without_finder_raises_a_clear_error(self):
        with self.assertRaisesMessage(TypeError, "No ExternalIDFinder subclass accepts MangaSource items"):
            ExternalIDFinder.for_item(MangaSource(name="Some source"))


class FindIdErrorTests(TestCase):
    def find_id(self, finder):
        with self.assertLogs("media_list.id_finders.external_id_finder", level="WARNING"):
            with self.assertRaises(ExternalIDFindError) as context:
                finder.find_id()
        return str(context.exception)

    def test_tmdb_http_error_shows_host_and_status(self):
        url = "https://api.themoviedb.org/3/search/movie?query=Memento"
        with mock.patch("media_list.integrations.tmdb_client.requests.get", return_value=fake_response(url, 401)):
            message = self.find_id(MovieIDFinder("Memento", tmdb_client=TMDBClient(access_token="SECRET")))
        self.assertEqual('Could not find the external ID for "Memento": api.themoviedb.org answered 401', message)

    def test_mangaupdates_connection_error(self):
        error = requests.ConnectionError("down", request=requests.Request("POST", SEARCH_URL).prepare())
        with mock.patch("media_list.id_finders.baka_id_finder.requests.post", side_effect=error):
            message = self.find_id(BakaIDFinder("Some manga"))
        self.assertEqual('Could not find the external ID for "Some manga": ConnectionError from api.mangaupdates.com',
                         message)

    def test_unexpected_search_response(self):
        with mock.patch.object(BakaSearchRetriever, "search", return_value=[{"no": "record"}]):
            message = self.find_id(BakaIDFinder("Some manga"))
        self.assertEqual('Could not find the external ID for "Some manga": KeyError', message)

    def test_no_results_keeps_its_message(self):
        with mock.patch.object(BakaSearchRetriever, "search", return_value=[]):
            with self.assertRaises(BakaSearchException) as context:
                BakaIDFinder("Some manga").find_id()
        self.assertEqual('Cannot find Mangaupdates page for series "Some manga"', str(context.exception))


class FetchExternalIDViewTests(TestCase):
    def setUp(self):
        self.manga = MangaSeries.objects.create(title="Some manga", interest=50)
        self.url = reverse("categories:manga:get_external_id", kwargs={"pk": self.manga.pk})

    def test_found_id_is_saved(self):
        result = {"hit_title": "Some manga", "record": {"url": "https://www.mangaupdates.com/series/aqw5kar/slug"}}
        with mock.patch.object(BakaSearchRetriever, "search", return_value=[result]):
            response = self.client.post(self.url)
        self.assertEqual(200, response.status_code)
        self.manga.refresh_from_db()
        self.assertEqual("aqw5kar", self.manga.baka_id)

    def test_no_results_is_a_502_with_the_message(self):
        with mock.patch.object(BakaSearchRetriever, "search", return_value=[]):
            response = self.client.post(self.url)
        self.assertEqual(502, response.status_code)
        self.assertEqual("text/plain", response["Content-Type"])
        self.assertEqual('Cannot find Mangaupdates page for series "Some manga"', response.text)
        self.manga.refresh_from_db()
        self.assertIsNone(self.manga.baka_id)

    def test_request_error_is_a_502_with_the_message(self):
        with mock.patch.object(BakaSearchRetriever, "search", side_effect=requests.Timeout("slow")):
            with self.assertLogs("media_list.id_finders.external_id_finder", level="WARNING"):
                response = self.client.post(self.url)
        self.assertEqual(502, response.status_code)
        self.assertEqual('Could not find the external ID for "Some manga": Timeout', response.text)
