"""Attempt a real read-only HubSpot companies API health check."""

from app.core.settings import ConfigurationError, load_settings
from app.integrations.hubspot import HubSpotClient, HubSpotError


def main() -> int:
    try:
        HubSpotClient(load_settings()).health_check()
    except (ConfigurationError, HubSpotError) as error:
        print(f"HubSpot project API: not connected ({error})")
        return 1

    print("HubSpot project API: connected; company read access verified")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
