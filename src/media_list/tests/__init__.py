import io
from pathlib import Path

import requests

SAMPLES_DIR = Path(__file__).resolve().parent / "samples"


def fake_response(url, status_code=200, content=b"", content_type=None):
    """A real requests.Response, so raise_for_status, streaming and the context manager behave as in production."""
    response = requests.Response()
    response.url = url
    response.status_code = status_code
    response.raw = io.BytesIO(content)
    if content_type is not None:
        response.headers["Content-Type"] = content_type
    return response
