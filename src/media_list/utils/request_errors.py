from urllib.parse import urlparse

import requests

# What a failed request or an unexpected response raises while talking to an external source. Anything else is a bug.
REQUEST_ERRORS = (requests.RequestException, ValueError, KeyError, TypeError)


class UnexpectedResponse(ValueError):
    """A response the code can't use (wrong type, too big...). Its message is written to be shown to the user."""


def short_reason(error):
    """What went wrong, for the user. Leaves out the error's own text (it can include a URL with credentials), except
    for UnexpectedResponse, whose message is safe to show."""
    if isinstance(error, UnexpectedResponse):
        return str(error)
    response = getattr(error, "response", None)
    if response is not None:
        return f"{urlparse(response.url).hostname} answered {response.status_code}"
    request = getattr(error, "request", None)
    if request is not None and request.url:
        return f"{type(error).__name__} from {urlparse(request.url).hostname}"
    return type(error).__name__
