"""Generate and save drafts without choosing channels or sending messages."""

from app.outreach.models import OutreachDraft, PersonalizationFact, create_draft
from app.outreach.repository import OutreachDraftRepository
from app.repositories.company_repository import CompanyRepository
from app.repositories.event_repository import EventRepository


class OutreachDraftService:
    def __init__(
        self,
        companies: CompanyRepository,
        drafts: OutreachDraftRepository,
        events: EventRepository,
    ):
        self.companies = companies
        self.drafts = drafts
        self.events = events

    def generate(
        self,
        company_id: int,
        contact_name: str | None = None,
        sender_name: str | None = None,
        context_fact: PersonalizationFact | None = None,
    ) -> tuple[int, OutreachDraft]:
        company = self.companies.get_by_id(company_id)
        if company is None:
            raise ValueError(f"Company {company_id} was not found.")

        draft = create_draft(
            company_id=company_id,
            company_name=company["company_name"],
            contact_name=contact_name,
            sender_name=sender_name,
            context_fact=context_fact,
        )
        execution_id = self.events.start_execution("outreach_draft_generation", "outreach_draft")
        try:
            self.events.record_event(
                execution_id,
                "outreach_draft_generation_started",
                "Channel-neutral outreach draft generation started.",
                {"company_id": company_id},
            )
            draft_id = self.drafts.create(draft)
            self.events.record_event(
                execution_id,
                "outreach_draft_saved",
                "Saved an unsent draft for later human review.",
                {"company_id": company_id, "outreach_draft_id": draft_id},
            )
            self.events.finish_execution(
                execution_id,
                "succeeded",
                records_processed=1,
                operations_succeeded=1,
            )
            return draft_id, draft
        except Exception as error:
            self.events.finish_execution(
                execution_id,
                "failed",
                operations_failed=1,
                error_details=f"{type(error).__name__}: {error}"[:2000],
            )
            raise
