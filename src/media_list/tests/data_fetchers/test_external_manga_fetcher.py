from unittest import mock

import requests
from django.core.files.base import File
from django.test import TestCase

from .test_baka_sources import (
    SHINGEKI_CODE, MockBakaApiRetriever, api_shingeki_english_publisher, api_shingeki_genres, load_sample_json,
)
from ...data_fetchers import ExternalMangaFetcher
from ...data_fetchers.baka_sources import BakaApiSource, BakaSourceError

ALL_DIGIT_CODE = "1234567"


class MockImageRetriever:
    def __init__(self, _image_url):
        pass

    def fetch(self):
        return {
            "name": 'FileMock',
            "content": mock.MagicMock(spec=File, name='FileMock'),
        }


class MockManga:
    """A manga with no info yet. Saving it does nothing."""
    external_info = None

    def __init__(self, baka_id=SHINGEKI_CODE):
        self.baka_id = baka_id

    @property
    def external_id(self):
        return self.baka_id

    def save(self):
        pass


def fetch(manga, retriever=None):
    retriever = retriever or MockBakaApiRetriever()
    baka_series = ExternalMangaFetcher(
        item=manga, source=BakaApiSource(retriever), image_retriever_class=MockImageRetriever,
    ).fetch()
    return baka_series, retriever


class ExternalMangaFetcherTests(TestCase):
    def setUp(self):
        self.manga = MockManga()
        self.baka_series, self.retriever = fetch(self.manga)

    def test_requests_the_item_code(self):
        self.assertEqual([SHINGEKI_CODE], self.retriever.requested_codes)

    def test_store_correct_baka_id(self):
        self.assertEqual(SHINGEKI_CODE, self.baka_series.baka_id)

    def test_item_id_is_unchanged(self):
        self.assertEqual(SHINGEKI_CODE, self.manga.baka_id)

    def test_store_correct_title(self):
        self.assertEqual("Shingeki no Kyojin", self.baka_series.title)

    def test_store_correct_genres(self):
        self.assertSetEqual(api_shingeki_genres, {str(genre) for genre in self.baka_series.genres.all()})

    def test_store_correct_keywords(self):
        scores = {str(keyword): keyword.score for keyword in self.baka_series.weighed_keywords.all()}
        self.assertEqual(220, len(scores))
        self.assertEqual(164, scores["Giant/s"])

    def test_store_correct_description(self):
        self.assertTrue(self.baka_series.description.startswith("From Kodansha:"))

    def test_store_correct_status(self):
        self.assertEqual("34 Volumes (Complete)", self.baka_series.status)

    def test_store_correct_authors_and_artists(self):
        self.assertSetEqual({"ISAYAMA Hajime"}, {str(author) for author in self.baka_series.authors.all()})
        self.assertSetEqual({"ISAYAMA Hajime"}, {str(artist) for artist in self.baka_series.artists.all()})

    def test_store_correct_year(self):
        self.assertEqual(2009, self.baka_series.year)

    def test_store_correct_publishers(self):
        self.assertEqual("Kodansha", self.baka_series.original_publisher)
        self.assertEqual(api_shingeki_english_publisher, self.baka_series.english_publisher)


class CoverTests(TestCase):
    def test_fetch_data_returns_the_cover_url_without_downloading_it(self):
        fetcher = ExternalMangaFetcher(MockManga(), source=BakaApiSource(MockBakaApiRetriever()))
        with mock.patch.object(fetcher, "image_retriever_class") as image_retriever_class:
            data = fetcher.fetch_data()
        image_retriever_class.assert_not_called()
        self.assertEqual("https://cdn.mangaupdates.com/image/i424594.png", data["image_url"])
        self.assertNotIn("image", data)

    def test_fetch_downloads_the_cover(self):
        fetcher = ExternalMangaFetcher(MockManga(), source=BakaApiSource(MockBakaApiRetriever()))
        with mock.patch.object(fetcher, "image_retriever_class", wraps=MockImageRetriever) as image_retriever_class:
            fetcher.fetch()
        image_retriever_class.assert_called_once_with("https://cdn.mangaupdates.com/image/i424594.png")

    def test_fetch_without_cover_downloads_nothing(self):
        series_json = load_sample_json()
        series_json["image"] = None
        fetcher = ExternalMangaFetcher(MockManga(), source=BakaApiSource(MockBakaApiRetriever(response=series_json)))
        with mock.patch.object(fetcher, "image_retriever_class") as image_retriever_class:
            baka_series = fetcher.fetch()
        image_retriever_class.assert_not_called()
        self.assertFalse(baka_series.image)


class AllDigitCodeTests(TestCase):
    def test_all_digit_id_is_fetched_as_a_code(self):
        manga = MockManga(baka_id=ALL_DIGIT_CODE)
        baka_series, retriever = fetch(manga)
        self.assertEqual([ALL_DIGIT_CODE], retriever.requested_codes)
        self.assertEqual(ALL_DIGIT_CODE, baka_series.baka_id)
        self.assertEqual(ALL_DIGIT_CODE, manga.baka_id)


class FetchErrorTests(TestCase):
    def test_api_error_is_raised(self):
        retriever = MockBakaApiRetriever(error=requests.ConnectionError("API down"))
        with self.assertRaises(BakaSourceError):
            fetch(MockManga(), retriever)
