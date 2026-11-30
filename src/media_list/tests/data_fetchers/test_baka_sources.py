import json
from unittest import TestCase as SimpleTestCase, mock

import requests

from .. import SAMPLES_DIR
from ...data_fetchers.baka_sources import BakaApiRetriever, BakaApiSource, BakaSourceError
from ...integrations import BakaApiParser
from ...serializers.baka_serializer import BakaSerializer

SAMPLE_API_PATH = SAMPLES_DIR / "sample_baka_api.json"
SHINGEKI_CODE = "aqw5kar"
SHINGEKI_API_ID = 23393951235

api_shingeki_genres = {
    "Action", "Drama", "Fantasy", "Horror", "Mature", "Mystery", "Psychological", "Shounen", "Supernatural", "Tragedy",
}
api_shingeki_english_publisher = (
    "Kodansha USA (34 Vols - Complete | Colossal Edition [5-in-1] 7 Vols - Complete; print| "
    "Omnibus Edition [3-in-1] 12 Vols - Complete; print)"
)


def load_sample_json():
    with open(SAMPLE_API_PATH, encoding="utf-8") as json_file:
        return json.load(json_file)


class MockBakaApiRetriever:
    def __init__(self, response=None, error=None):
        self.response = response
        self.error = error
        self.requested_codes = []

    def get(self, baka_code):
        self.requested_codes.append(baka_code)
        if self.error is not None:
            raise self.error
        return self.response if self.response is not None else load_sample_json()


class BakaApiSerializerTests(SimpleTestCase):
    def test_api_series_id_is_base_36_value_of_code(self):
        self.assertEqual(SHINGEKI_API_ID, BakaSerializer.api_series_id(SHINGEKI_CODE))

    def test_api_url(self):
        self.assertEqual(
            f"https://api.mangaupdates.com/v1/series/{SHINGEKI_API_ID}",
            BakaSerializer.api_url(SHINGEKI_CODE),
        )

    def test_all_digit_code_is_base_36_too(self):
        self.assertEqual(int("1234", 36), BakaSerializer.api_series_id("1234"))
        self.assertEqual("https://api.mangaupdates.com/v1/series/49360", BakaSerializer.api_url("1234"))


class BakaApiParserTests(SimpleTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.data = BakaApiParser(load_sample_json(), baka_id=SHINGEKI_CODE).parse()

    def test_keys(self):
        self.assertSetEqual(
            {"baka_id", "title", "genre_names", "keywords", "description", "status", "authors", "artists",
             "year", "original_publisher", "english_publisher", "image_url"},
            set(self.data),
        )

    def test_baka_id(self):
        self.assertEqual(SHINGEKI_CODE, self.data["baka_id"])

    def test_title(self):
        self.assertEqual("Shingeki no Kyojin", self.data["title"])

    def test_genres(self):
        self.assertSetEqual(api_shingeki_genres, set(self.data["genre_names"]))

    def test_keywords_use_votes_as_score(self):
        keywords = {keyword["name"]: keyword["score"] for keyword in self.data["keywords"]}
        self.assertEqual(220, len(keywords))
        self.assertEqual(164, keywords["Giant/s"])
        self.assertEqual(7, keywords["Clean Freak"])  # votes, not votes_plus - votes_minus (8 - 3)

    def test_description_keeps_markdown(self):
        self.assertTrue(self.data["description"].startswith("From Kodansha:"))
        self.assertIn("**Original Manga:**", self.data["description"])

    def test_status(self):
        self.assertEqual("34 Volumes (Complete)", self.data["status"])

    def test_authors_and_artists_split_by_type(self):
        isayama = {"id": "py2nfr7", "name": "ISAYAMA Hajime"}
        self.assertEqual([isayama], self.data["authors"])
        self.assertEqual([isayama], self.data["artists"])

    def test_year_is_int(self):
        self.assertEqual(2009, self.data["year"])

    def test_original_publisher_without_notes(self):
        self.assertEqual("Kodansha", self.data["original_publisher"])

    def test_english_publisher_keeps_full_notes(self):
        self.assertEqual(api_shingeki_english_publisher, self.data["english_publisher"])

    def test_image_url(self):
        self.assertEqual("https://cdn.mangaupdates.com/image/i424594.png", self.data["image_url"])


class BakaApiParserEdgeCaseTests(SimpleTestCase):
    def parse(self, **fields):
        return BakaApiParser({"title": "Some title", **fields}).parse()

    def test_missing_optional_fields(self):
        data = self.parse(image=None, year="", genres=None, categories=None, authors=None, publishers=None)
        self.assertIsNone(data["year"])
        self.assertIsNone(data["image_url"])
        self.assertEqual([], data["genre_names"])
        self.assertEqual([], data["keywords"])
        self.assertEqual([], data["authors"])
        self.assertEqual("", data["original_publisher"])
        self.assertEqual("", data["description"])

    def test_multiple_publishers_of_same_type_are_joined(self):
        data = self.parse(publishers=[
            {"publisher_name": "A", "type": "English", "notes": "1 Vol"},
            {"publisher_name": "B", "type": "English", "notes": ""},
            {"publisher_name": "C", "type": "Original", "notes": ""},
        ])
        self.assertEqual("A (1 Vol), B", data["english_publisher"])
        self.assertEqual("C", data["original_publisher"])


class BakaApiSourceTests(SimpleTestCase):
    def test_fetch_parses_the_response(self):
        retriever = MockBakaApiRetriever()
        data = BakaApiSource(retriever).fetch(SHINGEKI_CODE)
        self.assertEqual([SHINGEKI_CODE], retriever.requested_codes)
        self.assertEqual(SHINGEKI_CODE, data["baka_id"])
        self.assertEqual("Shingeki no Kyojin", data["title"])

    def test_all_digit_code_is_fetched(self):
        retriever = MockBakaApiRetriever()
        data = BakaApiSource(retriever).fetch("1234")
        self.assertEqual(["1234"], retriever.requested_codes)
        self.assertEqual("1234", data["baka_id"])

    def test_retriever_requests_the_base_36_url(self):
        with mock.patch("media_list.utils.http.requests.request") as request:
            request.return_value.json.return_value = {"title": "Some title"}
            BakaApiRetriever.get("1234")
        self.assertEqual(("GET", "https://api.mangaupdates.com/v1/series/49360"), request.call_args.args)

    def test_request_error_is_wrapped(self):
        retriever = MockBakaApiRetriever(error=requests.ConnectionError("API down"))
        with self.assertRaises(BakaSourceError):
            BakaApiSource(retriever).fetch(SHINGEKI_CODE)

    def test_unexpected_response_is_wrapped(self):
        retriever = MockBakaApiRetriever(response={"unexpected": "shape"})
        with self.assertRaises(BakaSourceError):
            BakaApiSource(retriever).fetch(SHINGEKI_CODE)
