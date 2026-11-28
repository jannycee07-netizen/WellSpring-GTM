"""Coordinate company research with pluggable approved-source providers."""

from app.repositories.company_repository import CompanyRepository
from app.repositories.event_repository import EventRepository
from app.repositories.research_repository import ResearchRepository
from app.research.models import CompanyResearchProvider, ResearchFinding


class CompanyResearchEngine:
    """Research and persist source-backed findings for a known company."""

    def __init__(
        self,
        companies: CompanyRepository,
        research: ResearchRepository,
        events: EventRepository,
    ):
        self.companies = companies
        self.research = research
        self.events = events

    def run(self, company_id: int, provider: CompanyResearchProvider) -> list[int]:
        company = self.companies.get_by_id(company_id)
        if company is None:
            raise ValueError(f"Company {company_id} was not found.")

        execution_id = self.events.start_execution("company_research", "company_research")
        self.events.record_event(
            execution_id,
            "research_started",
            "Company research started.",
            {"company_id": company_id},
        )
        stored_ids: list[int] = []
        try:
            findings = provider.research(company)
            for finding in findings:
                if not isinstance(finding, ResearchFinding):
                    raise TypeError("Research providers must return ResearchFinding items.")
                record_id = self.research.create(company_id, finding)
                stored_ids.append(record_id)
                self.events.record_event(
                    execution_id,
                    "research_finding_stored",
                    "Stored a source-backed company research finding.",
                    {"company_id": company_id, "research_record_id": record_id},
                )
            self.events.finish_execution(
                execution_id,
                "succeeded",
                records_processed=len(stored_ids),
                operations_succeeded=len(stored_ids),
            )
            return stored_ids
        except Exception as error:
            self.events.finish_execution(
                execution_id,
                "failed",
                records_processed=len(stored_ids),
                operations_succeeded=len(stored_ids),
                operations_failed=1,
                error_details=f"{type(error).__name__}: {error}"[:2000],
            )
            raise
