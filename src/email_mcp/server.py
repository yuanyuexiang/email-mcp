"""MCP server exposing a single `send_email` tool."""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from .auth import get_credentials
from .gmail import build_message, send

mcp = FastMCP("gmail-send")


@mcp.tool()
def send_email(
    to: list[str],
    subject: str,
    body: str,
    cc: list[str] | None = None,
    bcc: list[str] | None = None,
    body_html: str | None = None,
    attachments: list[str] | None = None,
) -> dict:
    """Send an email from the authorized Gmail account.

    Args:
        to: Recipient email addresses (at least one).
        subject: Email subject line.
        body: Plain-text body.
        cc: Optional CC addresses.
        bcc: Optional BCC addresses.
        body_html: Optional HTML alternative body.
        attachments: Optional list of local file paths to attach. Total <= 25MB.

    Returns:
        {"id": gmail message id, "threadId": gmail thread id, "to": recipients}.
    """
    creds = get_credentials()
    raw = build_message(
        to=to,
        subject=subject,
        body=body,
        cc=cc,
        bcc=bcc,
        body_html=body_html,
        attachments=attachments,
    )
    result = send(creds, raw)
    return {**result, "to": to}


def run() -> None:
    mcp.run()
