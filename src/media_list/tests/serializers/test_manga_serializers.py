from unittest import mock

from django.db import DatabaseError
from django.db.models.query import QuerySet
from django.test import TestCase

from ...models import MangaSeries
from ...serializers.manga_serializers import MangaSerializer


def save(instance=None, **data):
    serializer = MangaSerializer(instance, data={"interest": 50, **data}, partial=instance is not None)
    serializer.is_valid(raise_exception=True)
    return serializer.save()


class MangaSerializerTests(TestCase):
    def test_create_with_urls(self):
        manga = save(title="Some manga", urls=[{"url": "https://example.com/a"}])
        self.assertEqual(["https://example.com/a"], [url.url for url in manga.urls.all()])

    def test_failed_url_rolls_back_the_new_manga(self):
        with mock.patch.object(QuerySet, "get_or_create", side_effect=DatabaseError("broken")):
            with self.assertRaises(DatabaseError):
                save(title="Some manga", urls=[{"url": "https://example.com/a"}])
        self.assertFalse(MangaSeries.objects.exists())

    def test_failed_url_rolls_back_the_update(self):
        manga = MangaSeries.objects.create(title="Some manga", interest=50)
        with mock.patch.object(QuerySet, "get_or_create", side_effect=DatabaseError("broken")):
            with self.assertRaises(DatabaseError):
                save(manga, title="Changed", urls=[{"url": "https://example.com/a"}])
        manga.refresh_from_db()
        self.assertEqual("Some manga", manga.title)
