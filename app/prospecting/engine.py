"""Coordinate prospect discovery, deduplication, and execution audit."""

from app.prospecting.models import ProspectCandidate, ProspectSource
from app.repositories.company_repository import CompanyRepository
from app.repositories.event_repository import EventRepository


class ProspectingEngine:
    """Store sourced company candidates without qualification decisions."""

    def __init__(self, companies: CompanyRepository, events: EventRepository):
        self.companies = companies
        self.events = events

    def run(self, query: str, source: ProspectSource) -> dict[str, int]:
        query = query.strip()
        if not query:
            raise ValueError("Prospecting query cannot be empty.")

        execution_id = self.events.start_execution("prospecting", "prospecting")
        stored = duplicates = 0
        try:
            candidates = source.discover(query)
            for candidate in candidates:
                if not isinstance(candidate, ProspectCandidate):
                    raise TypeError("Prospect sources must return ProspectCandidate items.")
                existing = self.companies.get_by_domain(candidate.domain) if candidate.domain else None
                if existing:
                    duplicates += 1
                    self.events.record_event(
                        execution_id, "prospect_duplicate_skipped",
                        "Existing company candidate was skipped.",
                        {"company_id": existing["id"], "source_url": candidate.source_url},
                    )
                    continue
                company_id = self.companies.create(
                    company_name=candidate.company_name,
                    domain=candidate.domain,
                    website_url=candidate.website_url,
                    industry=candidate.industry,
                    country_code=candidate.country_code,
                    source_url=candidate.source_url,
                )
                stored += 1
                self.events.record_event(
                    execution_id, "prospect_candidate_stored",
                    "Stored a source-backed company candidate for review.",
                    {"company_id": company_id, "source_url": candidate.source_url},
                )
            self.events.finish_execution(
                execution_id, "succeeded", records_processed=stored + duplicates,
                operations_succeeded=stored, operations_failed=0,
            )
            return {"stored": stored, "duplicates": duplicates}
        except Exception as error:
            self.events.finish_execution(
                execution_id, "failed", records_processed=stored + duplicates,
                operations_succeeded=stored, operations_failed=1,
                error_details=f"{type(error).__name__}: {error}"[:2000],
            )
            raise
