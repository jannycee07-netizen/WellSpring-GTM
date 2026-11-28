"""Offline tests for the local Ollama API client."""

from io import BytesIO
import json
import unittest
from unittest.mock import patch

from app.core.settings import ConfigurationError, load_settings
from app.integrations.ollama_client import (
    OllamaClient,
    OllamaResponseError,
    OllamaUnavailableError,
)


def response(payload):
    return BytesIO(json.dumps(payload).encode("utf-8"))


class OllamaClientTests(unittest.TestCase):
    def test_client_refuses_non_local_server_urls(self):
        settings = load_settings({"OLLAMA_BASE_URL": "https://example.com"})

        with self.assertRaisesRegex(ConfigurationError, "localhost"):
            OllamaClient(settings)

    @patch("app.integrations.ollama_client.urlopen")
    def test_list_models_uses_local_tags_endpoint(self, urlopen):
        urlopen.return_value = response({"models": [{"name": "local-model:latest"}]})
        client = OllamaClient(load_settings({}))

        self.assertEqual(client.list_models(), ("local-model:latest",))
        request = urlopen.call_args.args[0]
        self.assertEqual(request.full_url, "http://127.0.0.1:11434/api/tags")
        self.assertEqual(urlopen.call_args.kwargs["timeout"], 60)

    @patch("app.integrations.ollama_client.urlopen")
    def test_chat_posts_non_streaming_request_and_returns_text(self, urlopen):
        urlopen.return_value = response({"message": {"role": "assistant", "content": "Hello"}})
        client = OllamaClient(load_settings({"OLLAMA_MODEL": "local-model:latest"}))

        answer = client.chat([{"role": "user", "content": "Hi"}])

        self.assertEqual(answer, "Hello")
        request = urlopen.call_args.args[0]
        body = json.loads(request.data)
        self.assertEqual(request.full_url, "http://127.0.0.1:11434/api/chat")
        self.assertEqual(body["model"], "local-model:latest")
        self.assertFalse(body["stream"])

    def test_chat_requires_a_model_name(self):
        client = OllamaClient(load_settings({}))

        with self.assertRaisesRegex(ConfigurationError, "OLLAMA_MODEL"):
            client.chat([{"role": "user", "content": "Hi"}])

    @patch("app.integrations.ollama_client.urlopen")
    def test_health_check_reports_if_configured_model_is_missing(self, urlopen):
        urlopen.return_value = response({"models": [{"name": "other-model"}]})
        client = OllamaClient(load_settings({"OLLAMA_MODEL": "wanted-model"}))

        health = client.health_check()

        self.assertTrue(health.available)
        self.assertFalse(health.configured_model_available)
        self.assertEqual(health.installed_models, ("other-model",))

    @patch("app.integrations.ollama_client.urlopen")
    def test_connection_failures_have_a_safe_error(self, urlopen):
        from urllib.error import URLError

        urlopen.side_effect = URLError("connection refused")
        client = OllamaClient(load_settings({}))

        with self.assertRaisesRegex(OllamaUnavailableError, "local Ollama server"):
            client.list_models()

    @patch("app.integrations.ollama_client.urlopen")
    def test_invalid_response_is_rejected(self, urlopen):
        urlopen.return_value = response({"unexpected": []})
        client = OllamaClient(load_settings({}))

        with self.assertRaisesRegex(OllamaResponseError, "model list"):
            client.list_models()


if __name__ == "__main__":
    unittest.main()
