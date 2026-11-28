"""Small, local-only client for Ollama's chat and model-list APIs."""

from dataclasses import dataclass
import json
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

from app.core.settings import ConfigurationError, Settings


class OllamaError(RuntimeError):
    """Base error for Ollama connection and response failures."""


class OllamaUnavailableError(OllamaError):
    """Raised when the local Ollama API cannot be reached."""


class OllamaResponseError(OllamaError):
    """Raised when Ollama returns an invalid or unsuccessful response."""


@dataclass(frozen=True)
class OllamaHealth:
    available: bool
    installed_models: tuple[str, ...]
    configured_model_available: bool | None


class OllamaClient:
    """Call a local Ollama server without adding a third-party dependency."""

    def __init__(self, settings: Settings):
        parsed_url = urlparse(settings.ollama_base_url)
        if (
            parsed_url.scheme != "http"
            or parsed_url.hostname not in {"localhost", "127.0.0.1", "::1"}
            or parsed_url.username
            or parsed_url.password
            or parsed_url.query
            or parsed_url.fragment
        ):
            raise ConfigurationError(
                "OLLAMA_BASE_URL must use HTTP on this computer (localhost)."
            )
        try:
            parsed_url.port
        except ValueError as error:
            raise ConfigurationError("OLLAMA_BASE_URL has an invalid port.") from error

        self.base_url = settings.ollama_base_url.rstrip("/")
        self.model = settings.ollama_model
        self.timeout_seconds = settings.ollama_timeout_seconds

    def list_models(self) -> tuple[str, ...]:
        """Return names of models already installed in the local Ollama server."""
        payload = self._request_json("GET", "/api/tags")
        models = payload.get("models")
        if not isinstance(models, list):
            raise OllamaResponseError("Ollama returned an invalid model list.")

        names = []
        for model in models:
            if not isinstance(model, dict):
                raise OllamaResponseError("Ollama returned an invalid model entry.")
            name = model.get("name") or model.get("model")
            if not isinstance(name, str) or not name.strip():
                raise OllamaResponseError("Ollama returned a model without a name.")
            names.append(name)
        return tuple(names)

    def health_check(self) -> OllamaHealth:
        """Check server reachability and whether the configured model is installed."""
        models = self.list_models()
        return OllamaHealth(
            available=True,
            installed_models=models,
            configured_model_available=(self.model in models if self.model else None),
        )

    def chat(self, messages: list[dict[str, str]]) -> str:
        """Return one non-streaming assistant reply for the supplied chat messages."""
        if not self.model:
            raise ConfigurationError("Set OLLAMA_MODEL to an installed local model name.")
        if not messages:
            raise ValueError("At least one chat message is required.")
        for message in messages:
            if (
                not isinstance(message, dict)
                or message.get("role") not in {"system", "user", "assistant", "tool"}
                or not isinstance(message.get("content"), str)
            ):
                raise ValueError("Each message needs a supported role and text content.")

        payload = self._request_json(
            "POST",
            "/api/chat",
            {"model": self.model, "messages": messages, "stream": False},
        )
        response = payload.get("message")
        if not isinstance(response, dict) or not isinstance(response.get("content"), str):
            raise OllamaResponseError("Ollama returned a chat response without text.")
        return response["content"]

    def _request_json(self, method: str, path: str, body: dict | None = None) -> dict:
        data = json.dumps(body).encode("utf-8") if body is not None else None
        request = Request(
            f"{self.base_url}{path}",
            data=data,
            headers={"Content-Type": "application/json"},
            method=method,
        )
        try:
            with urlopen(request, timeout=self.timeout_seconds) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except HTTPError as error:
            raise OllamaResponseError(
                f"Ollama returned HTTP {error.code} for {path}."
            ) from error
        except (URLError, TimeoutError, OSError) as error:
            raise OllamaUnavailableError(
                "Could not reach the local Ollama server at the configured address."
            ) from error
        except (UnicodeDecodeError, json.JSONDecodeError) as error:
            raise OllamaResponseError("Ollama returned invalid JSON.") from error

        if not isinstance(payload, dict):
            raise OllamaResponseError("Ollama returned an invalid response object.")
        if payload.get("error"):
            raise OllamaResponseError("Ollama reported an API error.")
        return payload
