"""Google Sheets API v4 adapter using the Python standard library only."""

from dataclasses import dataclass
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
import secrets
import time
from typing import Any, Sequence
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, quote, urlencode, urlparse
from urllib.request import Request, urlopen
import webbrowser

from app.core.settings import Settings


SHEETS_SCOPE = "https://www.googleapis.com/auth/spreadsheets"
SHEETS_API = "https://sheets.googleapis.com/v4/spreadsheets"
OAUTH_TOKEN_URL = "https://oauth2.googleapis.com/token"


class GoogleSheetsError(RuntimeError):
    """Raised when Google Sheets is unavailable or not configured."""


@dataclass(frozen=True)
class SheetHealth:
    title: str
    spreadsheet_id: str


class GoogleSheetsClient:
    """Read and export explicitly selected cell values through Sheets API v4."""

    def __init__(self, settings: Settings, opener=urlopen):
        self.settings = settings
        self._opener = opener
        self._access_token: str | None = None

    def health_check(self) -> SheetHealth:
        """Read spreadsheet metadata to verify authentication and access."""
        spreadsheet_id = self._require_spreadsheet()
        result = self._api_request(
            "GET",
            f"{SHEETS_API}/{quote(spreadsheet_id, safe='')}?fields=spreadsheetId,properties.title",
        )
        title = result.get("properties", {}).get("title", "")
        if not title:
            raise GoogleSheetsError("Google returned spreadsheet metadata without a title.")
        return SheetHealth(title=title, spreadsheet_id=spreadsheet_id)

    def read_rows(self, a1_range: str | None = None) -> list[list[Any]]:
        """Read a user-selected range; persistence is handled by the prospecting engine."""
        spreadsheet_id = self._require_spreadsheet()
        selected_range = self._require_range(a1_range)
        endpoint = (
            f"{SHEETS_API}/{quote(spreadsheet_id, safe='')}/values/"
            f"{quote(selected_range, safe='!:$') }?valueRenderOption=FORMATTED_VALUE"
        )
        result = self._api_request("GET", endpoint)
        return result.get("values", [])

    def append_rows(
        self,
        rows: Sequence[Sequence[Any]],
        a1_range: str | None = None,
        *,
        approved: bool = False,
    ) -> int:
        """Append selected rows only after the caller confirms human approval."""
        if not approved:
            raise GoogleSheetsError("Google Sheets writes require explicit human approval.")
        if not rows:
            raise GoogleSheetsError("Provide at least one row to append.")
        spreadsheet_id = self._require_spreadsheet()
        selected_range = self._require_range(a1_range)
        endpoint = (
            f"{SHEETS_API}/{quote(spreadsheet_id, safe='')}/values/"
            f"{quote(selected_range, safe='!:$')}:append?"
            "valueInputOption=RAW&insertDataOption=INSERT_ROWS"
        )
        result = self._api_request(
            "POST",
            endpoint,
            {"majorDimension": "ROWS", "values": [list(row) for row in rows]},
        )
        return int(result.get("updates", {}).get("updatedRows", 0))

    def _api_request(self, method: str, url: str, payload: dict | None = None) -> dict:
        token = self._get_access_token()
        body = json.dumps(payload).encode("utf-8") if payload is not None else None
        request = Request(
            url,
            data=body,
            method=method,
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/json",
                **({"Content-Type": "application/json"} if body is not None else {}),
            },
        )
        try:
            with self._opener(request, timeout=30) as response:
                return json.loads(response.read().decode("utf-8"))
        except HTTPError as error:
            raise GoogleSheetsError(
                f"Google Sheets API returned HTTP {error.code}; verify sheet access and OAuth scopes."
            ) from error
        except (URLError, TimeoutError) as error:
            raise GoogleSheetsError("Could not reach the Google Sheets API.") from error
        except (UnicodeDecodeError, json.JSONDecodeError) as error:
            raise GoogleSheetsError("Google Sheets API returned an invalid response.") from error

    def _get_access_token(self) -> str:
        if self._access_token:
            return self._access_token
        client_id, client_secret, auth_uri = self._read_oauth_client()
        token_path = Path(self.settings.google_sheets_token_file).expanduser()
        token = None
        if token_path.is_file():
            try:
                token = json.loads(token_path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError) as error:
                raise GoogleSheetsError("The saved Google token file is unreadable or invalid.") from error

        if token and token.get("refresh_token"):
            if float(token.get("expires_at", 0)) <= time.time() + 60:
                token = self._refresh_token(client_id, client_secret, token)
                self._save_token(token_path, token)
        elif not token or float(token.get("expires_at", 0)) <= time.time() + 60:
            token = self._authorize(client_id, client_secret, auth_uri)
            self._save_token(token_path, token)

        access_token = token.get("access_token") if token else None
        if not access_token:
            raise GoogleSheetsError("Google OAuth did not return an access token.")
        self._access_token = access_token
        return access_token

    def _read_oauth_client(self) -> tuple[str, str, str]:
        if not self.settings.google_sheets_credentials_file:
            raise GoogleSheetsError(
                "Set GOOGLE_SHEETS_CREDENTIALS_FILE to a local OAuth desktop-client JSON file."
            )
        path = Path(self.settings.google_sheets_credentials_file).expanduser()
        if not path.is_file():
            raise GoogleSheetsError(
                "Google OAuth client file is missing; follow docs/integrations.md to configure it."
            )
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            installed = data.get("installed", {})
            client_id = installed["client_id"]
            client_secret = installed["client_secret"]
            auth_uri = installed.get("auth_uri", "https://accounts.google.com/o/oauth2/v2/auth")
        except (OSError, json.JSONDecodeError, KeyError, TypeError) as error:
            raise GoogleSheetsError("The OAuth file must be a Google desktop app client JSON.") from error
        return client_id, client_secret, auth_uri

    def _authorize(self, client_id: str, client_secret: str, auth_uri: str) -> dict:
        state = secrets.token_urlsafe(24)
        verifier = secrets.token_urlsafe(64)
        import base64
        import hashlib

        challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest())
        challenge = challenge.rstrip(b"=").decode("ascii")
        received: dict[str, str] = {}

        class CallbackHandler(BaseHTTPRequestHandler):
            def do_GET(self):
                params = parse_qs(urlparse(self.path).query)
                received["state"] = params.get("state", [""])[0]
                received["code"] = params.get("code", [""])[0]
                received["error"] = params.get("error", [""])[0]
                self.send_response(200 if received["code"] else 400)
                self.send_header("Content-Type", "text/plain; charset=utf-8")
                self.end_headers()
                self.wfile.write(
                    b"Google sign-in received. You can close this browser tab."
                    if received["code"]
                    else b"Google sign-in failed. Return to the application."
                )

            def log_message(self, format, *args):
                return

        try:
            server = HTTPServer(("127.0.0.1", 0), CallbackHandler)
        except OSError as error:
            raise GoogleSheetsError("Could not start the local Google OAuth callback server.") from error
        server.timeout = 300
        redirect_uri = f"http://127.0.0.1:{server.server_port}"
        query = urlencode({
            "client_id": client_id,
            "redirect_uri": redirect_uri,
            "response_type": "code",
            "scope": SHEETS_SCOPE,
            "access_type": "offline",
            "prompt": "consent",
            "state": state,
            "code_challenge": challenge,
            "code_challenge_method": "S256",
        })
        if not webbrowser.open(f"{auth_uri}?{query}"):
            server.server_close()
            raise GoogleSheetsError("Could not open a browser for Google sign-in.")
        try:
            server.handle_request()
        finally:
            server.server_close()
        if received.get("state") != state:
            raise GoogleSheetsError("Google OAuth state validation failed or sign-in timed out.")
        if received.get("error") or not received.get("code"):
            raise GoogleSheetsError("Google sign-in was not completed.")
        return self._exchange_code(
            client_id, client_secret, received["code"], redirect_uri, verifier
        )

    def _exchange_code(
        self, client_id: str, client_secret: str, code: str,
        redirect_uri: str, verifier: str,
    ) -> dict:
        return self._token_request({
            "client_id": client_id,
            "client_secret": client_secret,
            "code": code,
            "code_verifier": verifier,
            "grant_type": "authorization_code",
            "redirect_uri": redirect_uri,
        })

    def _refresh_token(self, client_id: str, client_secret: str, token: dict) -> dict:
        try:
            updated = self._token_request({
                "client_id": client_id,
                "client_secret": client_secret,
                "refresh_token": token["refresh_token"],
                "grant_type": "refresh_token",
            })
        except GoogleSheetsError:
            return self._authorize(client_id, client_secret,
                                   "https://accounts.google.com/o/oauth2/v2/auth")
        updated["refresh_token"] = updated.get("refresh_token") or token["refresh_token"]
        return updated

    def _token_request(self, values: dict[str, str]) -> dict:
        request = Request(
            OAUTH_TOKEN_URL,
            data=urlencode(values).encode("ascii"),
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            method="POST",
        )
        try:
            with self._opener(request, timeout=30) as response:
                result = json.loads(response.read().decode("utf-8"))
        except (HTTPError, URLError, TimeoutError, UnicodeDecodeError, json.JSONDecodeError) as error:
            raise GoogleSheetsError("Google OAuth token exchange failed.") from error
        result["expires_at"] = time.time() + int(result.get("expires_in", 3600))
        return result

    @staticmethod
    def _save_token(token_path: Path, token: dict) -> None:
        token_path.parent.mkdir(parents=True, exist_ok=True)
        try:
            token_path.write_text(json.dumps(token), encoding="utf-8")
        except OSError as error:
            raise GoogleSheetsError("Could not save the local Google OAuth token.") from error

    def _require_spreadsheet(self) -> str:
        spreadsheet_id = self.settings.google_sheets_spreadsheet_id
        if not spreadsheet_id:
            raise GoogleSheetsError("Set GOOGLE_SHEETS_SPREADSHEET_ID in the local .env file.")
        return spreadsheet_id

    def _require_range(self, a1_range: str | None) -> str:
        selected_range = (a1_range or self.settings.google_sheets_range).strip()
        if not selected_range:
            raise GoogleSheetsError(
                "Provide a specific A1 range or set GOOGLE_SHEETS_RANGE in the local .env file."
            )
        return selected_range


class GoogleSheetsProspectSource:
    """Read sourced prospect rows from a selected sheet range."""

    REQUIRED_COLUMNS = {"company_name", "source_url"}

    def __init__(self, client: GoogleSheetsClient):
        self.client = client

    def discover(self, query: str):
        """Load rows using the Stage 6 candidate schema; query is unused."""
        from app.prospecting.models import ProspectCandidate

        del query
        rows = self.client.read_rows()
        if not rows:
            return []
        headers = [str(value).strip().lower() for value in rows[0]]
        missing = self.REQUIRED_COLUMNS - set(headers)
        if missing:
            raise ValueError(
                "Google Sheet is missing required columns: "
                + ", ".join(sorted(missing))
                + "."
            )
        candidates = []
        for row_number, row in enumerate(rows[1:], start=2):
            values = {
                header: str(row[index]).strip() if index < len(row) else ""
                for index, header in enumerate(headers)
            }
            if not any(values.values()):
                continue
            try:
                candidates.append(ProspectCandidate(
                    company_name=values.get("company_name", ""),
                    source_url=values.get("source_url", ""),
                    domain=values.get("domain") or None,
                    website_url=values.get("website_url") or None,
                    industry=values.get("industry") or None,
                    country_code=values.get("country_code") or None,
                ))
            except ValueError as error:
                raise ValueError(f"Invalid Google Sheet row {row_number}: {error}") from error
        return candidates


class GoogleSheetsExportService:
    """Audit explicit human-approved row exports without storing cell values."""

    def __init__(self, client: GoogleSheetsClient, events):
        self.client = client
        self.events = events

    def append_rows(self, rows, *, approved: bool = False) -> int:
        if not approved:
            raise GoogleSheetsError("Google Sheets writes require explicit human approval.")
        execution_id = self.events.start_execution("google_sheets_export", "google_sheets")
        try:
            self.events.record_event(
                execution_id,
                "google_sheets_export_started",
                "Approved export started; cell contents are not copied into the audit log.",
                {"spreadsheet_id": self.client.settings.google_sheets_spreadsheet_id},
            )
            rows_written = self.client.append_rows(rows, approved=True)
            self.events.record_event(
                execution_id,
                "google_sheets_export_completed",
                "Rows appended to the selected Google Sheets range.",
                {"rows_written": rows_written},
            )
            self.events.finish_execution(
                execution_id,
                "succeeded",
                records_processed=len(rows),
                operations_succeeded=rows_written,
                approval_status="approved",
            )
            return rows_written
        except Exception as error:
            self.events.finish_execution(
                execution_id,
                "failed",
                records_processed=len(rows),
                operations_failed=1,
                approval_status="approved",
                error_details=f"{type(error).__name__}: {error}"[:2000],
            )
            raise
