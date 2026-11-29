from django.test import TestCase

from ...models import BakaSeries, MangaPerson


class BakaSeriesStaffTests(TestCase):
    def setUp(self):
        self.baka_series = BakaSeries.objects.create(baka_id="abc1234", title="Test series")
        self.alice = MangaPerson.objects.create(name="Alice")
        self.bob = MangaPerson.objects.create(name="Bob")
        self.carol = MangaPerson.objects.create(name="Carol")

    def prefetched(self):
        return BakaSeries.objects.prefetch_related("authors", "artists").get(pk=self.baka_series.pk)

    def test_same_author_and_artist(self):
        self.baka_series.authors.add(self.alice)
        self.baka_series.artists.add(self.alice)
        self.assertTrue(self.baka_series.has_single_author())
        self.assertEqual(self.alice, self.baka_series.single_author())
        self.assertEqual([self.alice], self.baka_series.staff())
        self.assertFalse(self.baka_series.has_extra_staff())

    def test_different_author_and_artist(self):
        self.baka_series.authors.add(self.alice)
        self.baka_series.artists.add(self.bob)
        self.assertFalse(self.baka_series.has_single_author())
        self.assertIsNone(self.baka_series.single_author())
        self.assertEqual([self.alice, self.bob], self.baka_series.staff())
        self.assertFalse(self.baka_series.has_extra_staff())

    def test_extra_staff_shows_first_of_each_by_name(self):
        self.baka_series.authors.add(self.bob, self.alice)
        self.baka_series.artists.add(self.carol)
        self.assertEqual([self.alice, self.carol], self.baka_series.staff())
        self.assertTrue(self.baka_series.has_extra_staff())

    def test_no_staff(self):
        self.assertFalse(self.baka_series.has_single_author())
        self.assertEqual([], self.baka_series.staff())
        self.assertFalse(self.baka_series.has_extra_staff())

    def test_only_authors(self):
        self.baka_series.authors.add(self.alice)
        self.assertEqual([self.alice], self.baka_series.staff())

    def test_no_queries_when_prefetched(self):
        self.baka_series.authors.add(self.alice, self.bob)
        self.baka_series.artists.add(self.alice)
        baka_series = self.prefetched()
        with self.assertNumQueries(0):
            baka_series.has_single_author()
            baka_series.single_author()
            baka_series.staff()
            baka_series.has_extra_staff()
