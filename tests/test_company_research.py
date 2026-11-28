"""Offline tests for company research validation and orchestration."""

import unittest
from unittest.mock import Mock

from app.research.engine import CompanyResearchEngine
from app.research.models import ResearchFinding


class ResearchFindingTests(unittest.TestCase):
    def test_requires_source_url_and_valid_confidence(self):
        with self.assertRaisesRegex(ValueError, "source URL"):
            ResearchFinding("Company", "Finding", "example.com")
        with self.assertRaisesRegex(ValueError, "between 0 and 1"):
            ResearchFinding("Company", "Finding", "https://example.com", confidence=1.1)


class CompanyResearchEngineTests(unittest.TestCase):
    def setUp(self):
        self.companies = Mock()
        self.research = Mock()
        self.events = Mock()
        self.engine = CompanyResearchEngine(self.companies, self.research, self.events)
        self.finding = ResearchFinding(
            "Product launch",
            "The company announced a new product.",
            "https://example.com/news",
            confidence=0.9,
        )

    def test_research_is_persisted_and_audited(self):
        self.companies.get_by_id.return_value = {"id": 7, "company_name": "Example"}
        self.events.start_execution.return_value = "execution-1"
        self.research.create.return_value = 42
        provider = Mock()
        provider.research.return_value = [self.finding]

        record_ids = self.engine.run(7, provider)

        self.assertEqual(record_ids, [42])
        self.research.create.assert_called_once_with(7, self.finding)
        self.events.finish_execution.assert_called_once_with(
            "execution-1",
            "succeeded",
            records_processed=1,
            operations_succeeded=1,
        )

    def test_missing_company_does_not_start_execution(self):
        self.companies.get_by_id.return_value = None

        with self.assertRaisesRegex(ValueError, "not found"):
            self.engine.run(99, Mock())

        self.events.start_execution.assert_not_called()

    def test_provider_output_must_be_validated_finding(self):
        self.companies.get_by_id.return_value = {"id": 7, "company_name": "Example"}
        self.events.start_execution.return_value = "execution-1"
        provider = Mock()
        provider.research.return_value = ["unvalidated text"]

        with self.assertRaisesRegex(TypeError, "ResearchFinding"):
            self.engine.run(7, provider)

        self.events.finish_execution.assert_called_once()
        self.assertEqual(self.events.finish_execution.call_args.args[1], "failed")


if __name__ == "__main__":
    unittest.main()
