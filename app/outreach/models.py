"""Safe outreach draft inputs and outputs."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from urllib.parse import urlparse


@dataclass(frozen=True)
class PersonalizationFact:
    """A human-verified public fact that may be used in a draft."""

    statement: str
    source_url: str

    def __post_init__(self) -> None:
        statement = " ".join(self.statement.split())
        if not statement:
            raise ValueError("Personalization fact cannot be empty.")
        if len(statement) > 400:
            raise ValueError("Personalization fact cannot exceed 400 characters.")
        parsed = urlparse(self.source_url)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            raise ValueError("Personalization facts need an HTTP or HTTPS source URL.")
        if parsed.username or parsed.password:
            raise ValueError("Source URLs cannot contain embedded credentials.")
        object.__setattr__(self, "statement", statement)


@dataclass(frozen=True)
class OutreachDraft:
    company_id: int
    company_name: str
    subject: str
    body: str
    contact_name: str | None = None
    sender_name: str | None = None
    channel: str | None = None
    context_fact: PersonalizationFact | None = None
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def __post_init__(self) -> None:
        if self.company_id < 1:
            raise ValueError("company_id must be positive.")
        if not self.company_name.strip():
            raise ValueError("Company name cannot be empty.")
        if not self.subject.strip() or not self.body.strip():
            raise ValueError("Draft subject and body cannot be empty.")
        if self.channel is not None and not self.channel.strip():
            raise ValueError("Channel must be omitted until selected.")
        if self.created_at.tzinfo is None:
            raise ValueError("created_at must include a timezone.")


def create_draft(
    company_id: int,
    company_name: str,
    contact_name: str | None = None,
    sender_name: str | None = None,
    context_fact: PersonalizationFact | None = None,
) -> OutreachDraft:
    """Create a cautious draft using only owner-confirmed business language."""
    company_name = company_name.strip()
    greeting_name = contact_name.strip() if contact_name and contact_name.strip() else "there"
    sender = sender_name.strip() if sender_name and sender_name.strip() else "[Your name]"
    subject = f"Employee wellness at {company_name}"
    paragraphs = [
        f"Hello {greeting_name},",
        (
            "I'm reaching out from WellSpring Health & Wellness. We provide corporate "
            "health education and workplace wellness programmes."
        ),
    ]
    if context_fact:
        paragraphs.append(
            f"I saw this public information about {company_name}: “{context_fact.statement}”. "
            "I wanted to ask whether employee wellness is an area your team is considering."
        )
    else:
        paragraphs.append(
            "Would you be open to a brief conversation about your organisation's employee "
            "wellness priorities?"
        )
    paragraphs.extend([
        "If you are not the right person, would you point me to the colleague who handles this area?",
        "Regards,\n" + sender,
    ])
    return OutreachDraft(
        company_id=company_id,
        company_name=company_name,
        subject=subject,
        body="\n\n".join(paragraphs),
        contact_name=contact_name.strip() if contact_name and contact_name.strip() else None,
        sender_name=sender_name.strip() if sender_name and sender_name.strip() else None,
        context_fact=context_fact,
    )
