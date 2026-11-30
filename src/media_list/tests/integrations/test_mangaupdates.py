from django.test import SimpleTestCase

from ...integrations import mangaupdates

SHINGEKI_CODE = "aqw5kar"
SHINGEKI_API_ID = 23393951235


class SeriesUrlTests(SimpleTestCase):
    def test_series_url(self):
        self.assertEqual("https://www.mangaupdates.com/series/a1b2c3d4", mangaupdates.series_url("a1b2c3d4"))

    def test_series_api_url(self):
        self.assertEqual(
            f"https://api.mangaupdates.com/v1/series/{SHINGEKI_API_ID}", mangaupdates.series_api_url(SHINGEKI_CODE),
        )

    def test_all_digit_code_is_base_36_too(self):
        self.assertEqual("https://www.mangaupdates.com/series/1234", mangaupdates.series_url("1234"))
        self.assertEqual("https://api.mangaupdates.com/v1/series/49360", mangaupdates.series_api_url("1234"))

    def test_code_from_url(self):
        data = {
            "https://www.mangaupdates.com/series/5b8ska1/tangled-hyungjakga": "5b8ska1",
            "https://www.mangaupdates.com/series/5b8ska1": "5b8ska1",
            "https://www.mangaupdates.com/series.html?id=150000": None,
        }
        for url, expected in data.items():
            with self.subTest(url=url):
                self.assertEqual(expected, mangaupdates.code_from_url(url))


class ApiIdTests(SimpleTestCase):
    def test_api_id_is_base_36_value_of_code(self):
        self.assertEqual(SHINGEKI_API_ID, mangaupdates.api_id_from_code(SHINGEKI_CODE))

    def test_author_id_from_sample(self):
        self.assertEqual("py2nfr7", mangaupdates.code_from_api_id(56479861123))

    def test_inverse_of_api_id_from_code(self):
        for code in ("aqw5kar", "dn77cs0", "jacyd12", "1", "z"):
            with self.subTest(code=code):
                self.assertEqual(code, mangaupdates.code_from_api_id(mangaupdates.api_id_from_code(code)))

    def test_zero(self):
        self.assertEqual("0", mangaupdates.code_from_api_id(0))

    def test_negative_is_rejected(self):
        with self.assertRaises(ValueError):
            mangaupdates.code_from_api_id(-1)
