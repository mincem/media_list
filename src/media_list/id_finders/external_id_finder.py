import logging

from ..utils import REQUEST_ERRORS, short_reason

logger = logging.getLogger(__name__)


class ExternalIDFindError(Exception):
    """An expected failure to find an item's external ID (no search results, source down...). The user sees its
    message."""


class ExternalIDFinder:
    def __init__(self, title):
        self.title = title

    @classmethod
    def for_item(cls, item):
        subclass_for_item = next((subclass for subclass in cls.__subclasses__() if subclass.accepts(item)), None)
        if subclass_for_item is None:
            raise TypeError(f"No {cls.__name__} subclass accepts {type(item).__name__} items")
        return subclass_for_item(item.title)

    @classmethod
    def accepts(cls, item):
        raise NotImplementedError

    def get_id(self):
        raise NotImplementedError

    def find_id(self):
        """get_id, raising its request and parsing errors as an ExternalIDFindError."""
        try:
            return self.get_id()
        except REQUEST_ERRORS as error:
            logger.warning("Finding the external ID for %r failed", self.title, exc_info=True)
            raise ExternalIDFindError(
                f'Could not find the external ID for "{self.title}": {short_reason(error)}'
            ) from error
