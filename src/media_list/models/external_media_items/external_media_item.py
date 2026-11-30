from django.db import models

from ..base_models import TimestampedModel


class ExternalMediaItem(TimestampedModel):
    """Info about an item from an external source. Subclasses name their external ID field in `external_id_field`."""

    class Meta:
        abstract = True

    external_id_field = None

    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    year = models.PositiveSmallIntegerField(blank=True, null=True)

    @property
    def external_id(self):
        return getattr(self, self.external_id_field)
