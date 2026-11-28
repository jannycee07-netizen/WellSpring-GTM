"""Validated candidate records and source provider contracts."""

from dataclasses import dataclass
from typing import Protocol, Sequence
from urllib.parse import urlparse


@dataclass(frozen=True)
class ProspectCandidate:
    """An unqualified company candidate with source provenance."""

    company_name: str
    source_url: str
    domain: str | None = None
    website_url: str | None = None
    industry: str | None = None
    country_code: str | None = None

    def __post_init__(self) -> None:
        if not self.company_name.strip():
            raise ValueError("Candidate company name cannot be empty.")
        object.__setattr__(self, "company_name", self.company_name.strip())
        source = urlparse(self.source_url)
        if source.scheme not in {"http", "https"} or not source.netloc:
            raise ValueError("Candidates need an HTTP or HTTPS source URL.")
        if self.website_url:
            website = urlparse(self.website_url)
            if website.scheme not in {"http", "https"} or not website.hostname:
                raise ValueError("Candidate website must be an HTTP or HTTPS URL.")
        if self.domain:
            normalized_domain = self.domain.strip().lower().rstrip(".")
            if not normalized_domain or "/" in normalized_domain or "@" in normalized_domain:
                raise ValueError("Candidate domain must be a hostname only.")
            object.__setattr__(self, "domain", normalized_domain)
        if self.country_code and len(self.country_code.strip()) != 2:
            raise ValueError("Country code must contain two letters.")
        if self.country_code:
            object.__setattr__(self, "country_code", self.country_code.strip().upper())


class ProspectSource(Protocol):
    """A reviewed discovery channel that returns sourced candidates."""

    def discover(self, query: str) -> Sequence[ProspectCandidate]:
        """Discover candidates without qualifying them or inferring contacts."""
