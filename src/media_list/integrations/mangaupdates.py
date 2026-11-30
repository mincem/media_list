"""Mangaupdates IDs and URLs.

Series are identified by alphanumeric codes, as in the page URL www.mangaupdates.com/series/<code>; an all-digit
code like "1234" is a code too. The API identifies series and authors by the code's base-36 integer value instead.
"""
import re
from urllib.parse import urlparse

BASE_URL = "https://www.mangaupdates.com"
API_BASE_URL = "https://api.mangaupdates.com/v1"
SEARCH_URL = f"{API_BASE_URL}/series/search"
CODE_PATH_PATTERN = re.compile(r"/series/(\w+)/?.*")
BASE_36_DIGITS = "0123456789abcdefghijklmnopqrstuvwxyz"


def series_url(code):
    return f"{BASE_URL}/series/{code}"


def series_api_url(code):
    return f"{API_BASE_URL}/series/{api_id_from_code(code)}"


def api_id_from_code(code):
    """The API's ID for a code: the code's base-36 integer value."""
    return int(code, 36)


def code_from_api_id(api_id):
    """The code for an API ID (the inverse of api_id_from_code). Works for series and authors."""
    if api_id < 0:
        raise ValueError(f"Mangaupdates API IDs are not negative: {api_id}")
    code = ""
    while True:
        api_id, digit = divmod(api_id, 36)
        code = BASE_36_DIGITS[digit] + code
        if not api_id:
            return code


def code_from_url(url):
    """The code in a series page URL, or None if the URL has none."""
    match = CODE_PATH_PATTERN.match(urlparse(url).path)
    return match.group(1) if match else None
