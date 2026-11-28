"""Typed inputs and outputs for company research."""

from dataclasses import dataclass
from typing import Protocol, Sequence
from urllib.parse import urlparse


@dataclass(frozen=True)
class ResearchFinding:
    """One source-backed finding; interpretation must be labeled separately."""

    subject: str
    finding: str
    source_url: str
    evidence_type: str = "observed"
    confidence: float | None = None

    def __post_init__(self) -> None:
        if not self.subject.strip():
            raise ValueError("Research subject cannot be empty.")
        if not self.finding.strip():
            raise ValueError("Research finding cannot be empty.")
        parsed = urlparse(self.source_url)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            raise ValueError("Research findings need an HTTP or HTTPS source URL.")
        if not self.evidence_type.strip():
            raise ValueError("Evidence type cannot be empty.")
        if self.confidence is not None and not 0 <= self.confidence <= 1:
            raise ValueError("Confidence must be between 0 and 1.")


class CompanyResearchProvider(Protocol):
    """A replaceable adapter that researches a company through an approved source."""

    def research(self, company: dict) -> Sequence[ResearchFinding]:
        """Return source-backed findings without applying ICP or qualification rules."""
