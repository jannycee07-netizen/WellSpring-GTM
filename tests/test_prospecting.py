"""Offline tests for sourced prospect intake and duplicate handling."""

from unittest import TestCase
from unittest.mock import Mock
from io import StringIO
from unittest.mock import patch

from app.prospecting.csv_source import CsvProspectSource
from app.prospecting.engine import ProspectingEngine
from app.prospecting.models import ProspectCandidate


class ProspectCandidateTests(TestCase):
    def test_requires_company_name_and_http_source(self):
        with self.assertRaises(ValueError):
            ProspectCandidate(" ", "https://directory.example/acme")
        with self.assertRaises(ValueError):
            ProspectCandidate("Acme", "file:///tmp/source")


class ProspectingEngineTests(TestCase):
    def setUp(self):
        self.companies = Mock()
        self.events = Mock()
        self.events.start_execution.return_value = "run-1"
        self.engine = ProspectingEngine(self.companies, self.events)

    def test_stores_sourced_candidate_and_audits_run(self):
        source = Mock()
        candidate = ProspectCandidate("Acme", "https://directory.example/acme", "acme.example")
        source.discover.return_value = [candidate]
        self.companies.get_by_domain.return_value = None
        self.companies.create.return_value = 7

        result = self.engine.run("Nigerian employers", source)

        self.assertEqual(result, {"stored": 1, "duplicates": 0})
        self.companies.create.assert_called_once_with(
            company_name="Acme", domain="acme.example", website_url=None,
            industry=None, country_code=None, source_url="https://directory.example/acme",
        )
        self.events.finish_execution.assert_called_once()

    def test_skips_existing_domain_without_overwriting(self):
        source = Mock()
        source.discover.return_value = [
            ProspectCandidate("Acme Ltd", "https://directory.example/acme", "acme.example")
        ]
        self.companies.get_by_domain.return_value = {"id": 3}

        self.assertEqual(self.engine.run("employers", source), {"stored": 0, "duplicates": 1})
        self.companies.create.assert_not_called()
        self.events.record_event.assert_called_once()

    def test_rejects_empty_query_before_creating_execution(self):
        with self.assertRaises(ValueError):
            self.engine.run("  ", Mock())
        self.events.start_execution.assert_not_called()


class CsvProspectSourceTests(TestCase):
    @patch("app.prospecting.csv_source.Path.open")
    def test_imports_owner_supplied_rows_with_provenance(self, open_file):
        open_file.return_value.__enter__.return_value = StringIO(
            "company_name,domain,website_url,industry,country_code,source_url\n"
            "Acme,acme.example,https://acme.example,Technology,NG,https://directory.example/acme\n"
        )
        candidates = CsvProspectSource("prospects.csv").discover("unused")
        self.assertEqual(len(candidates), 1)
        self.assertEqual(candidates[0].company_name, "Acme")
        self.assertEqual(candidates[0].source_url, "https://directory.example/acme")

    @patch("app.prospecting.csv_source.Path.open")
    def test_rejects_csv_without_provenance_column(self, open_file):
        open_file.return_value.__enter__.return_value = StringIO("company_name\nAcme\n")
        with self.assertRaisesRegex(ValueError, "source_url"):
            CsvProspectSource("prospects.csv").discover("unused")
