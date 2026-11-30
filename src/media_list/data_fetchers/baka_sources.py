import requests

from .external_item_fetcher import ExternalItemFetchError
from ..serializers.baka_serializer import BakaSerializer
from ..integrations import BakaApiParser


class BakaApiRetriever:
    @staticmethod
    def get(baka_code):
        response = requests.get(BakaSerializer.api_url(baka_code), timeout=30)
        response.raise_for_status()
        return response.json()


class BakaSourceError(ExternalItemFetchError):
    pass


class BakaApiSource:
    """Fetches series data from the official Mangaupdates API."""

    def __init__(self, retriever=None):
        self.retriever = retriever or BakaApiRetriever()

    def fetch(self, baka_id):
        try:
            series_json = self.retriever.get(baka_id)
            return BakaApiParser(series_json, baka_id=baka_id).parse()
        except (requests.RequestException, ValueError, KeyError, TypeError) as error:
            raise BakaSourceError(f"Mangaupdates API failed for {baka_id}: {error!r}") from error
