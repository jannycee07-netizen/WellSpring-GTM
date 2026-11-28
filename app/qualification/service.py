"""Save a human-selected ICP review and audit its decision."""

from app.qualification.models import QualificationReview
from app.repositories.company_repository import CompanyRepository
from app.repositories.event_repository import EventRepository
from app.qualification.repository import QualificationRepository


class QualificationReviewService:
    """Persist an evidence matrix without calculating a score or verdict."""

    def __init__(
        self,
        companies: CompanyRepository,
        reviews: QualificationRepository,
        events: EventRepository,
    ):
        self.companies = companies
        self.reviews = reviews
        self.events = events

    def save(self, review: QualificationReview) -> int:
        company = self.companies.get_by_id(review.company_id)
        if company is None:
            raise ValueError(f"Company {review.company_id} was not found.")

        execution_id = self.events.start_execution("icp_qualification_review", "qualification_review")
        try:
            self.events.record_event(
                execution_id,
                "qualification_review_started",
                "Human ICP evidence review started.",
                {"company_id": review.company_id, "reviewer": review.reviewer.strip()},
            )
            review_id = self.reviews.create(review)
            self.events.record_event(
                execution_id,
                "qualification_review_saved",
                "Saved a human-selected qualification outcome and cited evidence.",
                {
                    "company_id": review.company_id,
                    "qualification_review_id": review_id,
                    "outcome": review.outcome.value,
                    "reviewer": review.reviewer.strip(),
                },
            )
            self.events.finish_execution(
                execution_id,
                "succeeded",
                records_processed=1,
                operations_succeeded=1,
            )
            return review_id
        except Exception as error:
            self.events.finish_execution(
                execution_id,
                "failed",
                records_processed=0,
                operations_failed=1,
                error_details=f"{type(error).__name__}: {error}"[:2000],
            )
            raise
