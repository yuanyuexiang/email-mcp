"""MIME construction + Gmail API send."""

from __future__ import annotations

import base64
import mimetypes
from email.message import EmailMessage
from pathlib import Path
from typing import Iterable

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

GMAIL_MAX_TOTAL_BYTES = 25 * 1024 * 1024  # Gmail attachment limit per message


def _attach_files(msg: EmailMessage, attachments: Iterable[str]) -> None:
    total = 0
    for raw in attachments:
        path = Path(raw).expanduser()
        if not path.exists():
            raise ValueError(f"Attachment not found: {path}")
        if not path.is_file():
            raise ValueError(f"Attachment is not a regular file: {path}")
        data = path.read_bytes()
        total += len(data)
        if total > GMAIL_MAX_TOTAL_BYTES:
            raise ValueError(
                f"Total attachment size exceeds Gmail's 25MB limit "
                f"(stopped at {path.name}, cumulative {total} bytes)."
            )
        ctype, _encoding = mimetypes.guess_type(path.name)
        if ctype is None:
            maintype, subtype = "application", "octet-stream"
        else:
            maintype, subtype = ctype.split("/", 1)
        msg.add_attachment(data, maintype=maintype, subtype=subtype, filename=path.name)


def build_message(
    *,
    to: list[str],
    subject: str,
    body: str,
    cc: list[str] | None = None,
    bcc: list[str] | None = None,
    body_html: str | None = None,
    attachments: list[str] | None = None,
) -> str:
    """Build a base64url-encoded RFC 2822 message ready for Gmail API."""
    if not to:
        raise ValueError("`to` must include at least one recipient.")

    msg = EmailMessage()
    msg["To"] = ", ".join(to)
    if cc:
        msg["Cc"] = ", ".join(cc)
    if bcc:
        msg["Bcc"] = ", ".join(bcc)
    msg["Subject"] = subject
    msg.set_content(body)
    if body_html:
        msg.add_alternative(body_html, subtype="html")

    if attachments:
        _attach_files(msg, attachments)

    return base64.urlsafe_b64encode(msg.as_bytes()).decode("ascii")


def send(creds: Credentials, raw_message: str) -> dict:
    """Send a pre-built raw message via Gmail API. Returns {id, threadId}."""
    service = build("gmail", "v1", credentials=creds, cache_discovery=False)
    result = (
        service.users()
        .messages()
        .send(userId="me", body={"raw": raw_message})
        .execute()
    )
    return {"id": result.get("id"), "threadId": result.get("threadId")}
