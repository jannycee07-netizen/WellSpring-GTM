"""Read and write company records in the dedicated project schema."""

from app.core.settings import Settings
from app.database.connection import SCHEMA_NAME, connect


class CompanyRepository:
    """Persist basic company identity without applying ICP decisions."""

    def __init__(self, settings: Settings):
        self.settings = settings

    def create(
        self,
        company_name: str,
        domain: str | None = None,
        website_url: str | None = None,
        industry: str | None = None,
        country_code: str | None = None,
        source_url: str | None = None,
    ) -> int:
        if not company_name.strip():
            raise ValueError("company_name cannot be empty.")
        connection = connect(self.settings)
        try:
            cursor = connection.cursor()
            cursor.execute(
                f"INSERT INTO {SCHEMA_NAME}.companies "
                "(company_name, domain, website_url, industry, country_code, source_url) "
                "VALUES (%s, %s, %s, %s, %s, %s)",
                (company_name.strip(), domain, website_url, industry, country_code, source_url),
            )
            connection.commit()
            return int(cursor.lastrowid)
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def get_by_id(self, company_id: int) -> dict | None:
        connection = connect(self.settings)
        try:
            cursor = connection.cursor(dictionary=True)
            cursor.execute(
                f"SELECT id, company_name, domain, website_url, industry, country_code, "
                f"employee_count, source_url, created_at, updated_at "
                f"FROM {SCHEMA_NAME}.companies WHERE id = %s",
                (company_id,),
            )
            return cursor.fetchone()
        finally:
            connection.close()

    def get_by_domain(self, domain: str) -> dict | None:
        """Find an existing company by its unique domain."""
        connection = connect(self.settings)
        try:
            cursor = connection.cursor(dictionary=True)
            cursor.execute(
                f"SELECT id, company_name, domain FROM {SCHEMA_NAME}.companies WHERE domain = %s",
                (domain.strip().lower(),),
            )
            return cursor.fetchone()
        finally:
            connection.close()
