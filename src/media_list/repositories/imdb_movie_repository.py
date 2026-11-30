from .external_item_repository import ExternalItemRepository, models_from_names, people_from_credits
from ..models import IMDBMovie, VideoGenre, VideoCountry, VideoPerson, VideoKeyword, MovieCastMember


class IMDBMovieRepository(ExternalItemRepository):
    model = IMDBMovie
    scalar_fields = (
        "imdb_id", "tmdb_id", "title", "original_title", "description", "runtime", "year", "rating",
    )

    def save_relations(self, instance, data):
        instance.plots.all().delete()
        for plot in data.get("plots") or []:
            instance.plots.create(text=plot)
        instance.countries.set(models_from_names(VideoCountry, data.get("countries") or []))
        instance.genres.set(models_from_names(VideoGenre, data.get("genres") or []))
        instance.keywords.set(models_from_names(VideoKeyword, data.get("keywords") or []))
        instance.ordered_cast.all().delete()
        add_cast(data.get("cast") or [], instance)
        instance.directors.set(people_from_credits(VideoPerson, data.get("directors") or []))


def add_cast(cast_data, imdb_movie):
    cast_members = people_from_credits(VideoPerson, cast_data)
    for cast_member, cast_member_data in zip(cast_members, cast_data):
        MovieCastMember.objects.create(movie=imdb_movie, member=cast_member, role=cast_member_data["role"])
