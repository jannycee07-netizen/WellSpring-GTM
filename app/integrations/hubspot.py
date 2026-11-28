"""Scoped, human-approved company synchronization with HubSpot CRM."""

from dataclasses import dataclass
import json
import re
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from urllib.parse import urlsplit

from app.core.settings import Settings


HUBSPOT_API = "https://api.hubapi.com"
DOMAIN_PATTERN = re.compile(r"^[a-zA-Z0-9.-]+$")


class HubSpotError(RuntimeError):
    """Raised when HubSpot is unavailable or an operation is not permitted."""


@dataclass(frozen=True)
class HubSpotHealth:
    authenticated: bool


@dataclass(frozen=True)
class CompanyMatch:
    record_id: str
    name: str
    domain: str


@dataclass(frozen=True)
class CompanySyncResult:
    status: str
    hubspot_company_id: str | None
    matches: tuple[CompanyMatch, ...] = ()


class HubSpotClient:
    """Call the CRM Companies API with a locally stored scoped service key."""

    def __init__(self, settings: Settings, opener=urlopen):
        self.settings = settings
        self._opener = opener

    def health_check(self) -> HubSpotHealth:
        """Perform a minimal read-only request to verify token and company read access."""
        self._request("GET", "/crm/v3/objects/companies?limit=1")
        return HubSpotHealth(authenticated=True)

    def find_companies_by_domain(self, domain: str) -> tuple[CompanyMatch, ...]:
        normalized_domain = _normalize_domain(domain)
        result = self._request(
            "POST",
            "/crm/v3/objects/companies/search",
            {
                "filterGroups": [{"filters": [{
                    "propertyName": "domain",
                    "operator": "EQ",
                    "value": normalized_domain,
                }]}],
                "properties": ["name", "domain"],
                "limit": 10,
            },
        )
        return tuple(
            CompanyMatch(
                record_id=str(record.get("id", "")),
                name=record.get("properties", {}).get("name", ""),
                domain=record.get("properties", {}).get("domain", ""),
            )
            for record in result.get("results", [])
        )

    def create_company(
        self,
        name: str,
        domain: str,
        website: str | None = None,
        *,
        approved: bool = False,
    ) -> str:
        """Create a company with only the owner-approved minimal field mapping."""
        if not approved:
            raise HubSpotError("HubSpot company writes require explicit human approval.")
        properties = {
            "name": _required_text(name, "company name"),
            "domain": _normalize_domain(domain),
        }
        if website and website.strip():
            parsed_website = urlsplit(website.strip())
            if parsed_website.scheme not in {"http", "https"} or not parsed_website.hostname:
                raise ValueError("Company website must be an HTTP or HTTPS URL.")
            properties["website"] = website.strip()
        result = self._request(
            "POST", "/crm/v3/objects/companies", {"properties": properties}
        )
        record_id = result.get("id")
        if not record_id:
            raise HubSpotError("HubSpot did not return the created company ID.")
        return str(record_id)

    def _request(self, method: str, path: str, payload: dict | None = None) -> dict:
        token = self.settings.hubspot_access_token
        if not token:
            raise HubSpotError("Set HUBSPOT_ACCESS_TOKEN in the local .env file first.")
        body = json.dumps(payload).encode("utf-8") if payload is not None else None
        request = Request(
            f"{HUBSPOT_API}{path}",
            data=body,
            method=method,
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/json",
                **({"Content-Type": "application/json"} if body is not None else {}),
            },
        )
        try:
            with self._opener(request, timeout=30) as response:
                return json.loads(response.read().decode("utf-8"))
        except HTTPError as error:
            if error.code == 401:
                message = "HubSpot rejected the configured token."
            elif error.code == 403:
                message = "The HubSpot key does not have the required company permissions."
            elif error.code == 429:
                message = "HubSpot rate limit reached; retry after the quota window resets."
            elif error.code == 400 and method == "POST" and path.endswith("/companies"):
                message = "HubSpot rejected the company fields; check account validation requirements."
            else:
                message = f"HubSpot CRM API returned HTTP {error.code}."
            raise HubSpotError(message) from error
        except (URLError, TimeoutError) as error:
            raise HubSpotError("Could not reach the HubSpot CRM API.") from error
        except (UnicodeDecodeError, json.JSONDecodeError) as error:
            raise HubSpotError("HubSpot CRM API returned an invalid response.") from error


class HubSpotCompanySyncService:
    """Search for a matching domain, then create only after a human approval."""

    def __init__(self, companies, hubspot: HubSpotClient, events):
        self.companies = companies
        self.hubspot = hubspot
        self.events = events

    def sync_company(self, company_id: int, *, approved: bool = False) -> CompanySyncResult:
        if not approved:
            raise HubSpotError("HubSpot company writes require explicit human approval.")
        company = self.companies.get_by_id(company_id)
        if company is None:
            raise ValueError(f"Company {company_id} was not found in wellspring_gtm.")
        domain = company.get("domain")
        if not domain:
            raise HubSpotError("A company needs a verified domain before HubSpot sync.")

        execution_id = self.events.start_execution("hubspot_company_sync", "hubspot")
        try:
            self.events.record_event(
                execution_id,
                "hubspot_company_sync_started",
                "Approved single-company sync started.",
                {"company_id": company_id, "domain": _normalize_domain(domain)},
            )
            matches = self.hubspot.find_companies_by_domain(domain)
            if matches:
                self.events.record_event(
                    execution_id,
                    "hubspot_company_duplicate_skipped",
                    "Matching HubSpot domain found; existing records were not changed.",
                    {"company_id": company_id, "hubspot_match_count": len(matches)},
                )
                self.events.finish_execution(
                    execution_id,
                    "succeeded",
                    records_processed=1,
                    operations_succeeded=0,
                    approval_status="approved",
                )
                if len(matches) > 1:
                    return CompanySyncResult("multiple_matches", None, matches)
                return CompanySyncResult("already_exists", matches[0].record_id, matches)

            hubspot_id = self.hubspot.create_company(
                name=company["company_name"],
                domain=domain,
                website=company.get("website_url"),
                approved=True,
            )
            self.events.record_event(
                execution_id,
                "hubspot_company_created",
                "Created one approved HubSpot company record.",
                {"company_id": company_id, "hubspot_company_id": hubspot_id},
            )
            self.events.finish_execution(
                execution_id,
                "succeeded",
                records_processed=1,
                operations_succeeded=1,
                approval_status="approved",
            )
            return CompanySyncResult("created", hubspot_id)
        except Exception as error:
            self.events.finish_execution(
                execution_id,
                "failed",
                records_processed=1,
                operations_failed=1,
                approval_status="approved",
                error_details=f"{type(error).__name__}: {error}"[:2000],
            )
            raise


def _normalize_domain(domain: str) -> str:
    normalized = domain.strip().lower().rstrip(".")
    labels = normalized.split(".")
    if (
        len(normalized) > 253
        or len(labels) < 2
        or not DOMAIN_PATTERN.fullmatch(normalized)
        or any(
            not label
            or len(label) > 63
            or label.startswith("-")
            or label.endswith("-")
            for label in labels
        )
    ):
        raise ValueError("Company domain must contain hostname characters only.")
    return normalized


def _required_text(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label.capitalize()} cannot be empty.")
    return value.strip()
