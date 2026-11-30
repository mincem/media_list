from django.db import models

from .base_models import NamedModel, MediaItem, MediaSource, Person
from ..categories import manga_category
from ..serializers.baka_serializer import BakaSerializer

STATUS_CHOICES = (
    ('U', 'Unknown Status'),
    ('N', 'Not Downloaded'),
    ('D', 'Downloading'),
    ('R', 'Downloaded Raw'),
    ('E', 'Edited Complete'),
    ('I', 'Edited Incomplete'),
)
DEFAULT_STATUS_CHOICE = STATUS_CHOICES[0][0]


class MangaSource(MediaSource):
    pass


class MangaSeries(MediaItem):
    category = manga_category
    source_class = MangaSource
    external_id_field = "baka_id"
    external_info_field = "baka_info"

    volumes = models.IntegerField(blank=True, null=True)
    has_omnibus = models.BooleanField(default=False)
    is_completed = models.BooleanField(default=False)
    is_read = models.BooleanField(default=False)
    source = models.ForeignKey("MangaSource", blank=True, null=True, on_delete=models.SET_NULL)
    status = models.CharField(max_length=1, choices=STATUS_CHOICES, default=DEFAULT_STATUS_CHOICE)
    # The help text is outdated (changing it needs a migration): old numeric IDs are no longer supported. Every ID is
    # an alphanumeric code, and an all-digit one like "1234" is a code too.
    baka_id = models.CharField(
        max_length=63, blank=True, null=True,
        help_text="Mangaupdates ID: either an old numeric ID or a new alphanumeric code",
    )
    baka_info = models.ForeignKey("BakaSeries", blank=True, null=True, on_delete=models.SET_NULL)

    def display_volumes(self):
        if self.volumes == 1 and self.is_completed:
            return 'Omnibus One-shot' if self.has_omnibus else 'One-shot'
        return f"{self.volumes}{'+' if not self.is_completed else ''} {'omnibus' if self.has_omnibus else 'volumes'}"

    @staticmethod
    def external_url_for(external_id):
        return BakaSerializer.alphanumeric_code_url(external_id)

    def incomplete(self):
        return self.volumes is None or not self.urls.count() or self.status == DEFAULT_STATUS_CHOICE


class MangaGenre(NamedModel):
    pass


class MangaKeyword(NamedModel):
    pass


class MangaSeriesKeyword(models.Model):
    class Meta:
        ordering = ['-score']

    baka_series = models.ForeignKey("BakaSeries", related_name="weighed_keywords", on_delete=models.CASCADE)
    keyword = models.ForeignKey("MangaKeyword", on_delete=models.CASCADE)
    score = models.SmallIntegerField(blank=True, null=True)

    def __str__(self):
        return str(self.keyword)


class MangaPerson(Person):
    external_id_field = "baka_author_id"

    baka_author_id = models.CharField(
        max_length=63, blank=True, null=True, unique=True,
        help_text="Mangaupdates author code, as in the author page URL (the API gives its base-36 number instead)",
    )
