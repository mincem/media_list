from unittest import mock

import requests
from django.test import SimpleTestCase, override_settings

from .. import fake_response
from ...utils import http

URL = "https://api.example.com/things"


@override_settings(HTTP_USER_AGENT="test-agent/1.0")
@mock.patch("media_list.utils.http.requests.request")
class HttpTests(SimpleTestCase):
    def test_get_sends_timeout_and_user_agent(self, request):
        request.return_value = fake_response(URL)
        response = http.get(URL, params={"q": "x"})
        self.assertIs(request.return_value, response)
        request.assert_called_once_with(
            "GET", URL, headers={"User-Agent": "test-agent/1.0"}, timeout=30, params={"q": "x"},
        )

    def test_post_keeps_extra_headers(self, request):
        request.return_value = fake_response(URL)
        http.post(URL, json={"a": 1}, headers={"Authorization": "Bearer x"})
        request.assert_called_once_with(
            "POST", URL, headers={"User-Agent": "test-agent/1.0", "Authorization": "Bearer x"}, timeout=30,
            json={"a": 1},
        )

    def test_error_status_raises_and_closes_the_response(self, request):
        request.return_value = fake_response(URL, status_code=503)
        with mock.patch.object(request.return_value, "close") as close:
            with self.assertRaises(requests.HTTPError):
                http.get(URL, stream=True)
        close.assert_called_once_with()
