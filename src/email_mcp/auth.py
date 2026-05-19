"""OAuth 2.0 flow + token persistence for the Gmail send scope."""

from __future__ import annotations

import os
from pathlib import Path

from google.auth.exceptions import RefreshError
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ["https://www.googleapis.com/auth/gmail.send"]

DEFAULT_CONFIG_DIR = Path.home() / ".config" / "email-mcp"


def _credentials_path() -> Path:
    return Path(os.environ.get("GMAIL_CREDENTIALS_PATH", DEFAULT_CONFIG_DIR / "credentials.json"))


def _token_path() -> Path:
    return Path(os.environ.get("GMAIL_TOKEN_PATH", DEFAULT_CONFIG_DIR / "token.json"))


def _save_token(creds: Credentials, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(creds.to_json())
    try:
        path.chmod(0o600)
    except OSError:
        pass


def load_credentials() -> Credentials | None:
    """Return non-interactive credentials (load + refresh only). None if missing or unusable."""
    token_path = _token_path()
    if not token_path.exists():
        return None
    creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)
    if creds.valid:
        return creds
    if creds.expired and creds.refresh_token:
        try:
            creds.refresh(Request())
        except RefreshError:
            return None
        _save_token(creds, token_path)
        return creds
    return None


def run_oauth_flow() -> Credentials:
    """Interactive OAuth flow. Opens a browser; writes token.json. Run once at setup."""
    creds_path = _credentials_path()
    if not creds_path.exists():
        raise FileNotFoundError(
            f"OAuth client secrets not found at {creds_path}. "
            "Download an OAuth 2.0 Client ID (Desktop app) from Google Cloud Console "
            "and place it there, or set GMAIL_CREDENTIALS_PATH."
        )
    flow = InstalledAppFlow.from_client_secrets_file(str(creds_path), SCOPES)
    creds = flow.run_local_server(port=0)
    _save_token(creds, _token_path())
    return creds


def get_credentials() -> Credentials:
    """For use inside the MCP server: load + refresh only, never prompt."""
    creds = load_credentials()
    if creds is None:
        raise RuntimeError(
            f"No valid Gmail credentials at {_token_path()}. "
            "Run `email-mcp auth` once to authorize."
        )
    return creds
