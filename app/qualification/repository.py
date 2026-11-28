"""Persist human qualification reviews inside the dedicated project schema."""

from datetime import timezone

from app.core.settings import Settings
from app.database.connection import SCHEMA_NAME, connect
from app.qualification.models import QualificationReview


class QualificationRepository:
    def __init__(self, settings: Settings):
        self.settings = settings

    def create(self, review: QualificationReview) -> int:
        connection = connect(self.settings)
        try:
            cursor = connection.cursor()
            cursor.execute(
                f"INSERT INTO {SCHEMA_NAME}.qualification_reviews "
                "(company_id, outcome, reviewer, rationale, reviewed_at) "
                "VALUES (%s, %s, %s, %s, %s)",
                (
                    review.company_id,
                    review.outcome.value,
                    review.reviewer.strip(),
                    review.rationale.strip(),
                    review.reviewed_at.astimezone(timezone.utc).replace(tzinfo=None),
                ),
            )
            review_id = int(cursor.lastrowid)
            for assessment in review.assessments:
                cursor.execute(
                    f"INSERT INTO {SCHEMA_NAME}.qualification_assessments "
                    "(review_id, dimension, assessment, reviewer_notes) VALUES (%s, %s, %s, %s)",
                    (review_id, assessment.dimension, assessment.assessment.value, assessment.notes.strip()),
                )
                assessment_id = int(cursor.lastrowid)
                for item in assessment.evidence:
                    cursor.execute(
                        f"INSERT INTO {SCHEMA_NAME}.qualification_evidence "
                        "(assessment_id, finding, source_url, observed_at, confidence) "
                        "VALUES (%s, %s, %s, %s, %s)",
                        (
                            assessment_id,
                            item.finding.strip(),
                            item.source_url,
                            item.observed_at.astimezone(timezone.utc).replace(tzinfo=None),
                            item.confidence,
                        ),
                    )
            connection.commit()
            return review_id
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()
