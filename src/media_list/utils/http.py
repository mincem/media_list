"""The one place requests to external sources go through, so they all get the same timeout, User-Agent and status
check."""
import requests
from django.conf import settings

TIMEOUT_SECONDS = 30


def get(url, **kwargs):
    return request("GET", url, **kwargs)


def post(url, **kwargs):
    return request("POST", url, **kwargs)


def request(method, url, headers=None, **kwargs):
    """Sends the request and returns the response, raising requests.HTTPError for an error status.

    Takes the same arguments as requests.request. With stream=True, use the response as a context manager to close it.
    """
    response = requests.request(
        method, url, headers={"User-Agent": settings.HTTP_USER_AGENT, **(headers or {})}, timeout=TIMEOUT_SECONDS,
        **kwargs,
    )
    try:
        response.raise_for_status()
    except requests.HTTPError:
        response.close()
        raise
    return response
