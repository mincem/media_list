from unittest import mock

from django.test import SimpleTestCase

from .. import fake_response
from ...utils import ImageRetriever, UnexpectedResponse
from ...utils.image_retriever import MAX_IMAGE_BYTES, image_name

COVER_URL = "https://cdn.mangaupdates.com/image/i424594.png"


def fetch(response):
    with mock.patch("media_list.utils.http.requests.request", return_value=response):
        result = ImageRetriever(response.url).fetch()
    return result


class ImageRetrieverTests(SimpleTestCase):
    def test_streams_the_download(self):
        response = fake_response(COVER_URL, content=b"png bytes", content_type="image/png")
        with mock.patch("media_list.utils.http.requests.request", return_value=response) as request:
            ImageRetriever(COVER_URL).fetch()
        self.assertEqual(("GET", COVER_URL), request.call_args.args)
        self.assertTrue(request.call_args.kwargs["stream"])

    def test_returns_name_and_content(self):
        result = fetch(fake_response(COVER_URL, content=b"png bytes", content_type="image/png"))
        self.assertEqual("i424594.png", result["name"])
        self.assertEqual(b"png bytes", result["content"].read())

    def test_rejects_content_that_is_not_an_image(self):
        with self.assertRaisesMessage(UnexpectedResponse, "cdn.mangaupdates.com sent text/html instead of an image"):
            fetch(fake_response(COVER_URL, content=b"<html>", content_type="text/html"))

    def test_rejects_a_response_without_content_type(self):
        with self.assertRaisesMessage(UnexpectedResponse, "sent no content type instead of an image"):
            fetch(fake_response(COVER_URL, content=b"???"))

    def test_rejects_an_image_over_the_limit(self):
        with self.assertRaisesMessage(UnexpectedResponse, "The image from cdn.mangaupdates.com is over 10 MB"):
            fetch(fake_response(COVER_URL, content=b"x" * (MAX_IMAGE_BYTES + 1), content_type="image/png"))

    def test_accepts_an_image_at_the_limit(self):
        result = fetch(fake_response(COVER_URL, content=b"x" * MAX_IMAGE_BYTES, content_type="image/jpeg"))
        self.assertEqual(MAX_IMAGE_BYTES, result["content"].size)


class ImageNameTests(SimpleTestCase):
    def test_names(self):
        data = {
            COVER_URL: "i424594.png",
            "https://image.tmdb.org/t/p/original/abc.jpg?width=500&token=x": "abc.jpg",
            "https://example.com/covers/My%20Cover.jpg": "My Cover.jpg",
            "https://example.com/": "cover",
            "https://example.com": "cover",
        }
        for url, expected in data.items():
            with self.subTest(url=url):
                self.assertEqual(expected, image_name(url))
