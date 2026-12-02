#!/usr/bin/env bash
# Copy staged research Cursor pack into local .cursor/ + seed cloud_in/agent/.
# Run from repo root. Agents cannot write .cursor/ (hook); humans/this script can.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SRC="$ROOT/agent_docs/drafts/cursor_rules"

if [[ ! -d "$SRC/rules" ]]; then
  echo "FAIL: missing $SRC/rules" >&2
  exit 1
fi

mkdir -p "$ROOT/.cursor/rules" "$ROOT/.cursor/agents" "$ROOT/.cursor/skills" "$ROOT/.cursor/commands"
mkdir -p "$ROOT/cloud_in/agent"

cp -a "$SRC/rules/." "$ROOT/.cursor/rules/"
cp -a "$SRC/agents/." "$ROOT/.cursor/agents/"
cp -a "$SRC/skills/." "$ROOT/.cursor/skills/"
cp -a "$SRC/commands/." "$ROOT/.cursor/commands/"
cp -a "$SRC/permissions.json" "$ROOT/.cursor/permissions.json"
cp -a "$SRC/cloud_in_agent/." "$ROOT/cloud_in/agent/"

echo "OK: research rules installed into .cursor/ and cloud_in/agent/"
echo "See agent_docs/drafts/CLOUD_RESEARCH_INSTALL.md"
