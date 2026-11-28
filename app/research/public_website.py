"""Fetch one owner-approved public homepage using Python's standard library."""

from collections.abc import Collection
from html.parser import HTMLParser
import ipaddress
import socket
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import HTTPRedirectHandler, Request, build_opener
from urllib.robotparser import RobotFileParser

from app.research.models import ResearchFinding


class ResearchSourceError(RuntimeError):
    """Raised when a public website cannot be fetched under source rules."""


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, file, code, message, headers, new_url):
        return None


class _PageTextParser(HTMLParser):
    SKIP_TAGS = {"script", "style", "noscript", "nav", "footer", "header", "iframe"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title_parts: list[str] = []
        self.text_parts: list[str] = []
        self.description = ""
        self._in_title = False
        self._skip_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "title":
            self._in_title = True
        if tag in self.SKIP_TAGS:
            self._skip_depth += 1
        if tag == "meta" and not self.description:
            values = {key.lower(): (value or "") for key, value in attrs}
            name = values.get("name", "").lower()
            prop = values.get("property", "").lower()
            if name == "description" or prop == "og:description":
                self.description = values.get("content", "").strip()

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self._in_title = False
        if tag in self.SKIP_TAGS and self._skip_depth:
            self._skip_depth -= 1

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title_parts.append(data)
        if not self._skip_depth:
            self.text_parts.append(data)


class PublicWebsiteProvider:
    """Capture title, description, and a short excerpt from an approved host.

    A host must be explicitly included in ``approved_hosts`` after its terms and
    access rules have been reviewed. This provider fetches only the supplied
    homepage, checks robots.txt, refuses redirects, and blocks non-public DNS.
    It does not infer buying signals or apply ICP rules. It uses no paid API or
    third-party Python package.
    """

    USER_AGENT = "WellSpringResearchBot/0.1"
    MAX_RESPONSE_BYTES = 1_000_000
    MAX_EXCERPT_CHARS = 2_000

    def __init__(
        self,
        approved_hosts: Collection[str],
        timeout: tuple[float, float] = (5.0, 15.0),
    ):
        self.approved_hosts = {host.lower().rstrip(".") for host in approved_hosts}
        self.timeout = timeout

    def research(self, company: dict) -> list[ResearchFinding]:
        website_url = company.get("website_url")
        parsed = urlparse(website_url or "")
        host = (parsed.hostname or "").lower().rstrip(".")
        if parsed.scheme not in {"http", "https"} or not host or parsed.username or parsed.password:
            raise ResearchSourceError("Company website must be a valid HTTP or HTTPS URL.")
        if host not in self.approved_hosts:
            raise ResearchSourceError("Company website host has not been approved for research.")

        self._require_public_host(host)
        self._check_robots(host, parsed.scheme, website_url)
        self._require_public_host(host)
        response = self._open_url(website_url)
        try:
            status = self._status(response)
            if 300 <= status < 400:
                raise ResearchSourceError("Website redirected; approve and configure the final host first.")
            if status >= 400:
                raise ResearchSourceError("Could not retrieve the approved company website.")
            content_type = response.headers.get("Content-Type", "").lower()
            if not content_type.startswith("text/html"):
                raise ResearchSourceError("Company website did not return an HTML page.")
            html = self._read_limited(response)
        finally:
            response.close()

        parser = _PageTextParser()
        parser.feed(html)
        title = " ".join(" ".join(parser.title_parts).split())
        page_text = " ".join(" ".join(parser.text_parts).split())
        excerpt = page_text[: self.MAX_EXCERPT_CHARS]
        evidence = "\n".join(
            part for part in (
                f"Page title: {title}" if title else "",
                f"Meta description: {parser.description}" if parser.description else "",
                f"Page text excerpt: {excerpt}" if excerpt else "",
            ) if part
        )
        if not evidence:
            raise ResearchSourceError("Company website contained no usable text evidence.")

        return [ResearchFinding(
            subject="Public website homepage capture",
            finding=evidence,
            source_url=website_url,
            evidence_type="observed",
        )]

    def _check_robots(self, host: str, scheme: str, page_url: str) -> None:
        robots_url = f"{scheme}://{host}/robots.txt"
        self._require_public_host(host)
        response = self._open_url(robots_url)
        try:
            status = self._status(response)
            if status == 404:
                return
            if 300 <= status < 400:
                raise ResearchSourceError("robots.txt redirected; refusing the website request.")
            if status >= 400:
                raise ResearchSourceError("Could not verify website access rules in robots.txt.")
            robots_text = self._read_limited(response, 256_000)
            parser = RobotFileParser(robots_url)
            parser.parse(robots_text.splitlines())
            if not parser.can_fetch(self.USER_AGENT, page_url):
                raise ResearchSourceError("robots.txt disallows access to this page.")
        finally:
            response.close()

    @staticmethod
    def _require_public_host(host: str) -> None:
        try:
            addresses = {
                ipaddress.ip_address(result[4][0])
                for result in socket.getaddrinfo(host, None, type=socket.SOCK_STREAM)
            }
        except (OSError, ValueError) as error:
            raise ResearchSourceError("Company website host could not be resolved safely.") from error
        if not addresses or any(not address.is_global for address in addresses):
            raise ResearchSourceError("Company website must resolve only to public IP addresses.")

    def _open_url(self, url: str):
        request = Request(url, headers={"User-Agent": self.USER_AGENT, "Accept": "text/html, text/plain"})
        opener = build_opener(_NoRedirect())
        try:
            return opener.open(request, timeout=max(self.timeout))
        except HTTPError as response:
            # Return HTTP status responses to the caller, which handles 404 and redirects explicitly.
            return response
        except (URLError, TimeoutError, OSError) as error:
            raise ResearchSourceError("Could not retrieve the approved company website.") from error

    @staticmethod
    def _status(response) -> int:
        return int(getattr(response, "status", getattr(response, "code", 200)))

    @classmethod
    def _read_limited(cls, response, byte_limit: int | None = None) -> str:
        maximum = byte_limit or cls.MAX_RESPONSE_BYTES
        content = bytearray()
        while True:
            chunk = response.read(16_384)
            if not chunk:
                break
            content.extend(chunk)
            if len(content) > maximum:
                raise ResearchSourceError(f"Response exceeds the {maximum // 1_000} KB limit.")
        charset = response.headers.get_content_charset() if hasattr(response.headers, "get_content_charset") else None
        return bytes(content).decode(charset or "utf-8", errors="replace")
