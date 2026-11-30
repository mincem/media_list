import json

from .baka_sources import BakaApiSource
from .external_item_fetcher import ExternalItemFetcher
from ..models import MangaSeries
from ..repositories import BakaSeriesRepository


class ExternalMangaFetcher(ExternalItemFetcher):
    repository_class = BakaSeriesRepository

    def __init__(self, item, source=None, image_retriever_class=None):
        super().__init__(item, image_retriever_class)
        self.source = source or BakaApiSource()

    @classmethod
    def accepts(cls, item):
        return isinstance(item, MangaSeries)

    def display_parsed_data(self):
        return json.dumps(self.fetch_data(), indent=2, default=str)

    def fetch_data(self):
        series_data = dict(self.source.fetch(self.item.baka_id))
        image_url = series_data.pop("image_url")
        if image_url is not None:
            series_data["image"] = self.image_retriever_class(image_url).fetch()
        return series_data
