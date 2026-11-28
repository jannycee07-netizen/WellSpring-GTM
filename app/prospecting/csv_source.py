"""Import owner-supplied prospect lists while preserving source provenance."""

import csv
from pathlib import Path
from app.prospecting.models import ProspectCandidate


class CsvProspectSource:
    """Read a CSV with required company_name and source_url columns.

    Optional columns are domain, website_url, industry, and country_code. This
    adapter does not scrape, qualify, or enrich data; it only imports supplied
    candidate rows and validates their provenance.
    """

    REQUIRED_COLUMNS = {"company_name", "source_url"}

    def __init__(self, path: str | Path):
        self.path = Path(path)

    def discover(self, query: str) -> list[ProspectCandidate]:
        del query  # CSV import has no search query; the interface remains pluggable.
        candidates: list[ProspectCandidate] = []
        with self.path.open("r", encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file)
            columns = {name.strip().lower() for name in (reader.fieldnames or [])}
            missing = self.REQUIRED_COLUMNS - columns
            if missing:
                raise ValueError(f"Prospect CSV is missing required columns: {', '.join(sorted(missing))}.")
            for row_number, row in enumerate(reader, start=2):
                values = {key.strip().lower(): (value or "").strip() for key, value in row.items() if key}
                try:
                    domain = values.get("domain") or None
                    if domain:
                        domain = domain.lower().rstrip(".")
                        if "/" in domain or "@" in domain:
                            raise ValueError("Domain must be a hostname only.")
                    candidates.append(ProspectCandidate(
                        company_name=values.get("company_name", ""),
                        source_url=values.get("source_url", ""),
                        domain=domain,
                        website_url=values.get("website_url") or None,
                        industry=values.get("industry") or None,
                        country_code=(values.get("country_code") or None),
                    ))
                except ValueError as error:
                    raise ValueError(f"Invalid prospect CSV row {row_number}: {error}") from error
        return candidates
