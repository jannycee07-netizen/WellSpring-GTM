"""Validated, non-scored ICP review inputs and human decisions."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from urllib.parse import urlparse


class QualificationOutcome(str, Enum):
    QUALIFIED = "qualified"
    NEEDS_REVIEW = "needs_review"
    INSUFFICIENT_INFORMATION = "insufficient_information"
    DISQUALIFIED = "disqualified"


class EvidenceAssessment(str, Enum):
    FIT = "fit"
    NOT_FIT = "not_fit"
    UNKNOWN = "unknown"
    CONFLICTING = "conflicting"


QUALIFICATION_DIMENSIONS = (
    "geographic_fit",
    "industry_fit",
    "company_size",
    "workforce_organisational_fit",
    "wellness_relevance",
    "buying_signal",
    "stakeholder_access",
    "timing",
)


@dataclass(frozen=True)
class EvidenceItem:
    finding: str
    source_url: str
    observed_at: datetime
    confidence: float | None = None

    def __post_init__(self) -> None:
        if not self.finding.strip():
            raise ValueError("Evidence finding cannot be empty.")
        parsed = urlparse(self.source_url)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            raise ValueError("Evidence needs an HTTP or HTTPS source URL.")
        if self.observed_at.tzinfo is None:
            raise ValueError("Evidence observed_at must include a timezone.")
        if self.confidence is not None and not 0 <= self.confidence <= 1:
            raise ValueError("Evidence confidence must be between 0 and 1.")


@dataclass(frozen=True)
class DimensionAssessment:
    dimension: str
    assessment: EvidenceAssessment
    notes: str = ""
    evidence: tuple[EvidenceItem, ...] = field(default_factory=tuple)

    def __post_init__(self) -> None:
        if self.dimension not in QUALIFICATION_DIMENSIONS:
            raise ValueError(f"Unknown qualification dimension: {self.dimension}.")
        if not isinstance(self.assessment, EvidenceAssessment):
            raise ValueError("Assessment must be an EvidenceAssessment value.")
        if self.assessment is not EvidenceAssessment.UNKNOWN and not self.evidence:
            raise ValueError("Fit, not-fit, and conflicting assessments need cited evidence.")
        if self.assessment is EvidenceAssessment.UNKNOWN and not self.notes.strip():
            raise ValueError("Unknown assessments need a note explaining what is missing.")


@dataclass(frozen=True)
class QualificationReview:
    company_id: int
    reviewer: str
    outcome: QualificationOutcome
    rationale: str
    assessments: tuple[DimensionAssessment, ...]
    reviewed_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def __post_init__(self) -> None:
        if self.company_id < 1:
            raise ValueError("company_id must be positive.")
        if not self.reviewer.strip():
            raise ValueError("A human reviewer is required.")
        if not isinstance(self.outcome, QualificationOutcome):
            raise ValueError("Outcome must be selected by a human reviewer.")
        if not self.rationale.strip():
            raise ValueError("A rationale is required for the human decision.")
        dimensions = [assessment.dimension for assessment in self.assessments]
        if len(dimensions) != len(set(dimensions)):
            raise ValueError("Each qualification dimension can be assessed only once per review.")
        if set(dimensions) != set(QUALIFICATION_DIMENSIONS):
            missing = sorted(set(QUALIFICATION_DIMENSIONS) - set(dimensions))
            raise ValueError(f"Every qualification dimension must be reviewed; missing: {', '.join(missing)}.")
        if self.reviewed_at.tzinfo is None:
            raise ValueError("reviewed_at must include a timezone.")
