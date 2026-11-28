"""Persist source-backed research in the dedicated WellSpring schema."""

from app.core.settings import Settings
from app.database.connection import SCHEMA_NAME, connect
from app.research.models import ResearchFinding


class ResearchRepository:
    """Store findings without making qualification or scoring decisions."""

    def __init__(self, settings: Settings):
        self.settings = settings

    def create(self, company_id: int, finding: ResearchFinding) -> int:
        connection = connect(self.settings)
        try:
            cursor = connection.cursor()
            cursor.execute(
                f"INSERT INTO {SCHEMA_NAME}.research_records "
                "(company_id, subject, finding, evidence_type, source_url, confidence) "
                "VALUES (%s, %s, %s, %s, %s, %s)",
                (
                    company_id,
                    finding.subject.strip(),
                    finding.finding.strip(),
                    finding.evidence_type.strip(),
                    finding.source_url,
                    finding.confidence,
                ),
            )
            connection.commit()
            return int(cursor.lastrowid)
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()
