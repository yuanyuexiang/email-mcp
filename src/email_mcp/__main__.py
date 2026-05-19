"""CLI entry point: default starts the MCP server; `auth` runs the OAuth flow."""

from __future__ import annotations

import sys

from .auth import run_oauth_flow
from .server import run as run_server


def main() -> None:
    args = sys.argv[1:]
    if args and args[0] == "auth":
        creds = run_oauth_flow()
        scopes = ", ".join(creds.scopes or [])
        print(f"Authorized. Token saved. Scopes: {scopes}")
        return
    run_server()


if __name__ == "__main__":
    main()
