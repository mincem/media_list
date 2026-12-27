from django.test import TestCase

from ...models import BakaSeries, MangaPerson, MangaSeries


class MangaDetailViewStaffTests(TestCase):
    """Every author and artist is shown as a badge, whether or not they are the same person."""

    def setUp(self):
        self.alice, self.bob, self.carol = [
            MangaPerson.objects.create(name=name) for name in ("Alice", "Bob", "Carol")
        ]
        self.manga_series = MangaSeries.objects.create(title="Test series", interest=50)

    def assert_badges(self, authors, artists, expected_counts):
        baka_series = BakaSeries.objects.create(title="Test series")
        baka_series.authors.set(authors)
        baka_series.artists.set(artists)
        self.manga_series.external_info = baka_series
        self.manga_series.save()

        response = self.client.get(f"/categories/manga/{self.manga_series.id}/detail/")
        for person, count in expected_counts.items():
            badge = f'<span class="badge text-bg-info">{person}</span>'
            self.assertContains(response, badge, count=count, html=True)

    def test_single_author_who_is_also_the_artist(self):
        self.assert_badges([self.alice], [self.alice], {self.alice: 1})

    def test_different_author_and_artist(self):
        self.assert_badges([self.alice], [self.bob], {self.alice: 1, self.bob: 1})

    def test_several_authors_and_artists(self):
        self.assert_badges(
            [self.alice, self.bob], [self.alice, self.carol], {self.alice: 2, self.bob: 1, self.carol: 1}
        )
