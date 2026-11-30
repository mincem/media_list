import posixpath
from urllib.parse import unquote, urlparse

import requests
from django.core.files.base import ContentFile

from .request_errors import UnexpectedResponse

MAX_IMAGE_BYTES = 10 * 1024 * 1024
CHUNK_BYTES = 64 * 1024
DEFAULT_NAME = "cover"


class ImageRetriever:
    """Downloads a cover image, checking that it is an image and capping its size."""

    def __init__(self, image_url):
        self.image_url = image_url

    def fetch(self):
        with requests.get(self.image_url, timeout=30, stream=True) as response:
            response.raise_for_status()
            check_is_image(response)
            content = read_capped(response)
        return {
            "name": image_name(self.image_url),
            "content": ContentFile(content),
        }


def image_name(image_url):
    """The file name in the URL's path (so a query string is left out), or a default one."""
    return posixpath.basename(unquote(urlparse(image_url).path)) or DEFAULT_NAME


def check_is_image(response):
    content_type = response.headers.get("Content-Type", "")
    if not content_type.startswith("image/"):
        raise UnexpectedResponse(
            f"{urlparse(response.url).hostname} sent {content_type or 'no content type'} instead of an image"
        )


def read_capped(response):
    """Reads the body, stopping as soon as it goes over the limit, so a huge file is never fully downloaded."""
    content = bytearray()
    for chunk in response.iter_content(CHUNK_BYTES):
        content.extend(chunk)
        if len(content) > MAX_IMAGE_BYTES:
            raise UnexpectedResponse(
                f"The image from {urlparse(response.url).hostname} is over {MAX_IMAGE_BYTES // (1024 * 1024)} MB"
            )
    return bytes(content)
