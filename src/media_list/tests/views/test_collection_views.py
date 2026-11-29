from django.conf import settings
from django.test import TestCase

from ...models import MangaSeries


class CollectionViewCSRFCookieTests(TestCase):
    """The detail modal on list and grid pages posts forms using the CSRF cookie, so these pages must set it."""

    def setUp(self):
        self.manga_series = MangaSeries.objects.create(title="Test series", interest=50)

    def assert_sets_csrf_cookie(self, path):
        response = self.client.get(path)
        self.assertEqual(200, response.status_code)
        self.assertIn(settings.CSRF_COOKIE_NAME, response.cookies)

    def test_list_sets_csrf_cookie(self):
        self.assert_sets_csrf_cookie("/categories/manga/")

    def test_list_with_open_series_sets_csrf_cookie(self):
        self.assert_sets_csrf_cookie(f"/categories/manga/{self.manga_series.id}/")

    def test_grid_sets_csrf_cookie(self):
        self.assert_sets_csrf_cookie("/categories/manga/grid/")

    def test_movie_list_sets_csrf_cookie(self):
        self.assert_sets_csrf_cookie("/categories/movie/")
