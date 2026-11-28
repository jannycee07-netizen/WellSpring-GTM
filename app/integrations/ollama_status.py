"""Command-line health check for the local Ollama server."""

from app.core.settings import ConfigurationError, load_settings
from app.integrations.ollama_client import OllamaClient, OllamaError


def main() -> int:
    try:
        health = OllamaClient(load_settings()).health_check()
    except (ConfigurationError, OllamaError) as error:
        print(f"Ollama check failed: {error}")
        return 1

    print("Ollama server: available")
    print("Installed models: " + (", ".join(health.installed_models) or "none"))
    if health.configured_model_available is None:
        print("OLLAMA_MODEL is not configured; set it to an installed model name.")
    elif health.configured_model_available:
        print("Configured model: available")
    else:
        print("Configured model: not installed; update OLLAMA_MODEL or install it locally.")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
