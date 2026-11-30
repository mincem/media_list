from django.db import models
from ordered_model.models import OrderedModel

from .base_models import MediaItem
from .video_models import VideoSource
from ..categories import movie_category
from ..integrations import imdb_tag

STATUS_CHOICES = (
    ('U', 'Unknown Status'),
    ('N', 'Not Downloaded'),
    ('D', 'Downloaded'),
    ('S', 'Streaming'),
)
DEFAULT_STATUS_CHOICE = STATUS_CHOICES[0][0]


class Movie(MediaItem):
    category = movie_category
    source_class = VideoSource
    external_id_field = "imdb_id"
    external_info_field = "imdb_info"

    is_watched = models.BooleanField(default=False)
    status = models.CharField(max_length=1, choices=STATUS_CHOICES, default=DEFAULT_STATUS_CHOICE)
    source = models.ForeignKey("VideoSource", blank=True, null=True, on_delete=models.SET_NULL)
    imdb_id = models.PositiveIntegerField(blank=True, null=True)
    imdb_info = models.ForeignKey("IMDBMovie", blank=True, null=True, on_delete=models.SET_NULL)

    @staticmethod
    def external_url_for(external_id):
        return f"https://www.imdb.com/title/{imdb_tag(external_id)}/"


class MoviePlot(OrderedModel):
    movie = models.ForeignKey("IMDBMovie", related_name="plots", on_delete=models.CASCADE)
    text = models.TextField(blank=True)
    order_with_respect_to = 'movie'

    def __str__(self):
        return str(self.text)


class MovieCastMember(OrderedModel):
    movie = models.ForeignKey("IMDBMovie", related_name="ordered_cast", on_delete=models.CASCADE)
    member = models.ForeignKey("VideoPerson", on_delete=models.CASCADE)
    role = models.CharField(max_length=255)
    order_with_respect_to = 'movie'

    def __str__(self):
        return str(self.member)
