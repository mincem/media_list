import logging

from django.db import transaction

from ..utils import REQUEST_ERRORS, ImageRetriever, short_reason

logger = logging.getLogger(__name__)


class ExternalItemFetchError(Exception):
    """An expected failure to get an item's info (source down, series not found...). The user sees its message."""


class ExternalItemFetcher:
    """Fetches an item's info from an external source and stores it on the item.

    Subclasses set `repository_class` (an ExternalItemRepository) and implement `fetch_data`.
    """
    repository_class = None

    def __init__(self, item, image_retriever_class=None):
        if not item.external_id:
            raise ExternalItemFetchError(f'"{item.title}" has no external ID yet, so its info cannot be fetched')
        self.item = item
        self.image_retriever_class = image_retriever_class or ImageRetriever

    @classmethod
    def for_item(cls, item):
        return cls.class_for(item)(item)

    @classmethod
    def class_for(cls, item):
        subclass_for_item = next((subclass for subclass in cls.__subclasses__() if subclass.accepts(item)), None)
        if subclass_for_item is None:
            raise TypeError(f"No {cls.__name__} subclass accepts {type(item).__name__} items")
        return subclass_for_item

    @classmethod
    def accepts(cls, item):
        raise NotImplementedError

    def fetch_data(self):
        """Requests the item's data from the source and returns it parsed, ready to store, with the cover's URL (or
        None) as `image_url`. The cover itself is downloaded by fetch()."""
        raise NotImplementedError

    def fetch(self):
        """Fetches the item's info, stores it, points the item at it and saves the item.

        If the item's info is for the item's external ID, it's updated in place. Otherwise (the ID was changed), new
        info is created and the old info is deleted, unless another item uses it.
        Everything is fetched before anything is written, and the writes are made in one transaction. If fetching fails,
        nothing is written, and the error is raised as an ExternalItemFetchError.
        """
        current_info = self.item.external_info
        data = self.fetch_data_or_raise()
        is_refresh = current_info is not None and str(current_info.external_id) == str(self.item.external_id)
        repository = self.repository_class()  # pylint: disable=not-callable  # Set by subclasses
        with transaction.atomic():
            if is_refresh:
                info = repository.update(current_info, **data)
            else:
                info = repository.create(**data)
            self.item.external_info = info
            self.item.save()
            if current_info is not None and not is_refresh:
                self.delete_info_if_unused(type(self.item), current_info)
        return info

    def fetch_data_or_raise(self):
        """The data to store, with the cover downloaded into `image`. Request and parsing errors (the cover's too) are
        raised as an ExternalItemFetchError."""
        try:
            data = dict(self.fetch_data())
            image_url = data.pop("image_url", None)
            if image_url is not None:
                data["image"] = self.image_retriever_class(image_url).fetch()
            return data
        except REQUEST_ERRORS as error:
            logger.warning("Fetching the info for %r failed", self.item.title, exc_info=True)
            raise ExternalItemFetchError(
                f'Could not fetch the info for "{self.item.title}": {short_reason(error)}'
            ) from error

    @classmethod
    def delete_info_if_unused(cls, item_model, info):
        """Deletes the info (and its cover, on commit) unless an item of `item_model` still points at it."""
        if not item_model.objects.filter(**{item_model.external_info_field: info}).exists():
            cls.repository_class().delete(info)  # pylint: disable=not-callable  # Set by subclasses
