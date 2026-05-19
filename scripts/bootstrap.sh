#!/usr/bin/env bash
# Idempotent setup for the email-mcp plugin's Python environment.
# Runs at SessionStart. Reinstalls deps only when pyproject.toml/uv.lock change.

set -euo pipefail

if ! command -v uv >/dev/null 2>&1; then
  echo "[email-mcp] ERROR: 'uv' not found in PATH." >&2
  echo "[email-mcp] Install with: curl -LsSf https://astral.sh/uv/install.sh | sh" >&2
  exit 1
fi

ROOT="${CLAUDE_PLUGIN_ROOT:?CLAUDE_PLUGIN_ROOT not set}"
DATA="${CLAUDE_PLUGIN_DATA:?CLAUDE_PLUGIN_DATA not set}"

mkdir -p "$DATA"
STAMP_SRC="$ROOT/uv.lock"
STAMP_DST="$DATA/.uv.lock.stamp"

# Sync only when the lockfile changes (or on first run).
if ! cmp -s "$STAMP_SRC" "$STAMP_DST" 2>/dev/null; then
  echo "[email-mcp] Installing/refreshing Python dependencies into $DATA/.venv ..." >&2
  UV_PROJECT_ENVIRONMENT="$DATA/.venv" uv sync --directory "$ROOT" --frozen >&2
  cp "$STAMP_SRC" "$STAMP_DST"
  echo "[email-mcp] Dependencies ready." >&2
fi
