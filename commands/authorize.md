---
description: One-time Gmail OAuth authorization for email-mcp. Opens a browser to approve gmail.send scope.
---

Run the Gmail OAuth authorization flow for the email-mcp plugin. Execute this bash command exactly as written:

```bash
UV_PROJECT_ENVIRONMENT="${CLAUDE_PLUGIN_DATA}/.venv" \
GMAIL_CREDENTIALS_PATH="${user_config.credentials_path}" \
GMAIL_TOKEN_PATH="${CLAUDE_PLUGIN_DATA}/token.json" \
uv --directory "${CLAUDE_PLUGIN_ROOT}" run --no-sync email-mcp auth
```

This launches a local web server, opens the user's browser for Google sign-in, and on success writes `token.json` into the plugin's data directory. After it completes, tell the user the plugin is ready — they should run `/mcp` to (re)load the MCP server, then they can send mail.

If the command fails because `credentials.json` is missing or invalid, tell the user to re-run `/plugin` and re-supply a valid path in the configuration dialog.
