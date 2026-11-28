"""Offline tests for the approved public website research adapter."""

from io import BytesIO
from unittest import TestCase
from unittest.mock import patch

from app.research.public_website import PublicWebsiteProvider, ResearchSourceError, _NoRedirect


class FakeResponse:
    def __init__(self, status=200, content_type="text/plain", body=b""):
        self.status = status
        self.headers = {"Content-Type": content_type}
        self.body = BytesIO(body)
        self.closed = False

    def read(self, size=-1):
        return self.body.read(size)

    def close(self):
        self.closed = True


class PublicWebsiteProviderTests(TestCase):
    def setUp(self):
        self.provider = PublicWebsiteProvider({"example.com"})
        self.company = {"website_url": "https://example.com/"}
        self.dns = patch(
            "app.research.public_website.socket.getaddrinfo",
            return_value=[(None, None, None, None, ("8.8.8.8", 0))],
        )
        self.dns.start()
        self.addCleanup(self.dns.stop)

    def test_captures_public_page_text_with_source_url(self):
        robots = FakeResponse(body=b"User-agent: *\nAllow: /\n")
        page = FakeResponse(
            content_type="text/html; charset=utf-8",
            body=(b"<html><head><title>Example Health</title>"
                  b"<meta name='description' content='Workplace wellness'></head>"
                  b"<body><nav>Ignore navigation</nav><main>We support employee health.</main>"
                  b"</body></html>"),
        )
        with patch.object(self.provider, "_open_url", side_effect=[robots, page]) as open_url:
            findings = self.provider.research(self.company)

        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0].source_url, "https://example.com/")
        self.assertIn("Example Health", findings[0].finding)
        self.assertIn("Workplace wellness", findings[0].finding)
        self.assertIn("We support employee health.", findings[0].finding)
        self.assertNotIn("Ignore navigation", findings[0].finding)
        self.assertEqual(open_url.call_args_list[0].args, ("https://example.com/robots.txt",))
        self.assertEqual(open_url.call_args_list[1].args, ("https://example.com/",))
        self.assertTrue(robots.closed)
        self.assertTrue(page.closed)

    def test_rejects_hosts_without_owner_approval(self):
        with patch.object(self.provider, "_open_url") as open_url:
            with self.assertRaisesRegex(ResearchSourceError, "not been approved"):
                self.provider.research({"website_url": "https://other.example/"})
        open_url.assert_not_called()

    def test_respects_robots_disallow_rules(self):
        robots = FakeResponse(body=b"User-agent: *\nDisallow: /\n")
        with patch.object(self.provider, "_open_url", return_value=robots) as open_url:
            with self.assertRaisesRegex(ResearchSourceError, "robots.txt disallows"):
                self.provider.research(self.company)
        open_url.assert_called_once_with("https://example.com/robots.txt")
        self.assertTrue(robots.closed)

    def test_rejects_non_public_dns_before_requesting(self):
        with patch(
            "app.research.public_website.socket.getaddrinfo",
            return_value=[(None, None, None, None, ("127.0.0.1", 0))],
        ), patch.object(self.provider, "_open_url") as open_url:
            with self.assertRaisesRegex(ResearchSourceError, "public IP"):
                self.provider.research(self.company)
        open_url.assert_not_called()

    def test_no_redirect_handler_refuses_automatic_redirects(self):
        handler = _NoRedirect()
        request = object()
        self.assertIsNone(handler.redirect_request(request, None, 302, "Found", {}, "https://other.example"))

    def test_rejects_oversized_page(self):
        robots = FakeResponse(body=b"User-agent: *\nAllow: /\n")
        page = FakeResponse(content_type="text/html", body=b"x" * (self.provider.MAX_RESPONSE_BYTES + 1))
        with patch.object(self.provider, "_open_url", side_effect=[robots, page]):
            with self.assertRaisesRegex(ResearchSourceError, "exceeds"):
                self.provider.research(self.company)
        self.assertTrue(page.closed)


if __name__ == "__main__":
    import unittest

    unittest.main()
