from .external_item_repository import ExternalItemRepository, models_from_names, people_from_credits
from ..models import MangaPerson, MangaGenre, BakaSeries, MangaKeyword


class BakaSeriesRepository(ExternalItemRepository):
    model = BakaSeries
    scalar_fields = (
        "baka_id", "title", "description", "status", "year", "original_publisher", "english_publisher",
    )

    def save_relations(self, instance, data):
        instance.genres.set(models_from_names(MangaGenre, data.get("genre_names") or []))
        instance.authors.set(people_from_credits(MangaPerson, data.get("authors") or []))
        instance.artists.set(people_from_credits(MangaPerson, data.get("artists") or []))
        replace_keywords(data.get("keywords") or [], instance)


def replace_keywords(keywords_data, baka_series):
    """Replaces the series' keyword links, so the scores of keywords that were already linked are updated too.

    Only the links (MangaSeriesKeyword) are deleted: the MangaKeyword rows are shared with other series.
    """
    baka_series.weighed_keywords.all().delete()
    for keyword_data in keywords_data:
        keyword = MangaKeyword.objects.get_or_create(name=keyword_data["name"])[0]
        baka_series.keywords.add(keyword, through_defaults={"score": keyword_data["score"]})
