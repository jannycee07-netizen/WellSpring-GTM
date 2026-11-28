"""Persist draft-only outreach material in the project schema."""

import json
from datetime import timezone

from app.core.settings import Settings
from app.database.connection import SCHEMA_NAME, connect
from app.outreach.models import OutreachDraft


class OutreachDraftRepository:
    def __init__(self, settings: Settings):
        self.settings = settings

    def create(self, draft: OutreachDraft) -> int:
        connection = connect(self.settings)
        try:
            cursor = connection.cursor()
            cursor.execute(
                f"INSERT INTO {SCHEMA_NAME}.outreach_drafts "
                "(company_id, channel, subject, body, context_sources, status, created_at) "
                "VALUES (%s, %s, %s, %s, %s, 'draft', %s)",
                (
                    draft.company_id,
                    draft.channel,
                    draft.subject.strip(),
                    draft.body.strip(),
                    json.dumps([draft.context_fact.source_url] if draft.context_fact else []),
                    draft.created_at.astimezone(timezone.utc).replace(tzinfo=None),
                ),
            )
            connection.commit()
            return int(cursor.lastrowid)
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()
