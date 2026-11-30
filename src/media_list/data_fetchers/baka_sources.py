from .external_item_fetcher import ExternalItemFetchError
from ..serializers.baka_serializer import BakaSerializer
from ..integrations import BakaApiParser
from ..utils import REQUEST_ERRORS, http


class BakaApiRetriever:
    @staticmethod
    def get(baka_code):
        return http.get(BakaSerializer.api_url(baka_code)).json()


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
        except REQUEST_ERRORS as error:
            raise BakaSourceError(f"Mangaupdates API failed for {baka_id}: {error!r}") from error
