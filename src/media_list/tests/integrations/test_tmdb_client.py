from unittest import mock

from django.test import TestCase, override_settings

from ...integrations import TMDBClient, imdb_number, imdb_tag


def mock_response(json_data):
    response = mock.Mock()
    response.json.return_value = json_data
    return response


class TestIMDbIDs(TestCase):
    def test_imdb_tag(self):
        self.assertEqual("tt0034583", imdb_tag(34583))
        self.assertEqual("tt10872600", imdb_tag(10872600))

    def test_imdb_number(self):
        self.assertEqual(34583, imdb_number("tt0034583"))
        self.assertEqual(10872600, imdb_number("tt10872600"))
        self.assertIsNone(imdb_number(None))
        self.assertIsNone(imdb_number(""))


@mock.patch("media_list.utils.http.requests.request")
class TestTMDBClient(TestCase):
    @override_settings(TMDB_ACCESS_TOKEN="settings-token")
    def test_reads_access_token_from_settings(self, get):
        get.return_value = mock_response({"results": []})
        TMDBClient().search_movies("Memento")
        self.assertEqual("Bearer settings-token", get.call_args.kwargs["headers"]["Authorization"])

    def test_token_is_not_in_the_url(self, get):
        get.return_value = mock_response({"results": []})
        TMDBClient("token").search_movies("Memento")
        self.assertNotIn("token", get.call_args.args[1])
        self.assertNotIn("token", str(get.call_args.kwargs["params"]))

    def test_search_movies(self, get):
        get.return_value = mock_response({"results": [{"id": 77}]})
        self.assertEqual([{"id": 77}], TMDBClient("key").search_movies("Memento"))
        get.assert_called_once()
        self.assertEqual(("GET", "https://api.themoviedb.org/3/search/movie"), get.call_args.args)
        self.assertEqual({"query": "Memento"}, get.call_args.kwargs["params"])
        self.assertEqual("Bearer key", get.call_args.kwargs["headers"]["Authorization"])

    def test_movie_appends_credits_and_keywords(self, get):
        get.return_value = mock_response({"id": 77})
        TMDBClient("key").movie(77)
        get.assert_called_once()
        self.assertEqual(("GET", "https://api.themoviedb.org/3/movie/77"), get.call_args.args)
        self.assertEqual({"append_to_response": "credits,keywords"}, get.call_args.kwargs["params"])
        self.assertEqual("Bearer key", get.call_args.kwargs["headers"]["Authorization"])

    def test_find_movie_by_imdb_id(self, get):
        get.return_value = mock_response({"movie_results": [{"id": 77}], "tv_results": []})
        self.assertEqual(77, TMDBClient("key").find_movie_by_imdb_id(209144))
        get.assert_called_once()
        self.assertEqual(("GET", "https://api.themoviedb.org/3/find/tt0209144"), get.call_args.args)
        self.assertEqual({"external_source": "imdb_id"}, get.call_args.kwargs["params"])
        self.assertEqual("Bearer key", get.call_args.kwargs["headers"]["Authorization"])

    def test_find_movie_by_imdb_id_without_results(self, get):
        get.return_value = mock_response({"movie_results": []})
        self.assertIsNone(TMDBClient("key").find_movie_by_imdb_id(1))

    def test_raises_on_http_errors(self, get):
        get.return_value = mock_response({})
        get.return_value.raise_for_status.side_effect = Exception("401 Unauthorized")
        with self.assertRaises(Exception):
            TMDBClient("key").search_movies("Memento")
