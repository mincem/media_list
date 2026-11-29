from django.db import models

from .external_media_item import ExternalMediaItem
from ...serializers.baka_serializer import BakaSerializer


class BakaSeries(ExternalMediaItem):
    baka_id = models.CharField(max_length=63)
    genres = models.ManyToManyField("MangaGenre", related_name="series")
    keywords = models.ManyToManyField("MangaKeyword", related_name="series", through="MangaSeriesKeyword")
    status = models.CharField(max_length=255, blank=True)
    authors = models.ManyToManyField("MangaPerson", related_name="series_as_author")
    artists = models.ManyToManyField("MangaPerson", related_name="series_as_artist")
    original_publisher = models.CharField(max_length=255, blank=True)
    english_publisher = models.CharField(max_length=255, blank=True)
    image = models.ImageField(upload_to="manga_images/", blank=True, null=True)

    def __str__(self):
        return f"({self.baka_id}) {self.title}"

    @property
    def external_id(self):
        return self.baka_id

    def url(self):
        return BakaSerializer().url(self)

    def simple_genre_list(self):
        return ", ".join(str(genre) for genre in self.genres.all())

    # The staff methods read authors and artists through all(), so a queryset that prefetches them
    # (prefetch_related("baka_info__authors", "baka_info__artists")) runs no further queries.

    def single_author(self):
        if self.has_single_author():
            return self.authors.all()[0]
        return None

    def has_single_author(self):
        authors, artists = list(self.authors.all()), list(self.artists.all())
        return len(authors) == 1 and len(artists) == 1 and authors[0] == artists[0]

    def staff(self):
        """The first author and the first artist, or just one of them when they are the same person."""
        authors, artists = list(self.authors.all()), list(self.artists.all())
        if len(authors) == 1 and len(artists) == 1 and authors[0] == artists[0]:
            return authors
        return authors[:1] + artists[:1]

    def has_extra_staff(self):
        return len(self.authors.all()) + len(self.artists.all()) > 2
