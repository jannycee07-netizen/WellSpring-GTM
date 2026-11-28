"""Guardrails for the project database migration files."""

from pathlib import Path
import unittest


MIGRATIONS_DIR = Path(__file__).parents[1] / "app" / "database" / "migrations"


class SchemaSafetyTests(unittest.TestCase):
    def test_migrations_only_name_the_dedicated_schema(self):
        for migration in MIGRATIONS_DIR.glob("[0-9]*.sql"):
            with self.subTest(migration=migration.name):
                sql = migration.read_text(encoding="utf-8").lower()
                self.assertNotIn("drop database", sql)
                self.assertNotIn("drop table", sql)
                self.assertIn("wellspring_gtm.", sql)


if __name__ == "__main__":
    unittest.main()
