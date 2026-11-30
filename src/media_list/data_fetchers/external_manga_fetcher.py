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

    def fetch_data(self):
        return self.source.fetch(self.item.baka_id)
