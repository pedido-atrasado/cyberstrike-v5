#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BRIDGE="$ROOT_DIR/cyberstrike/bridge.py"
AGENT="$ROOT_DIR/cyberstrike/agent.py"

if [[ $# -lt 1 ]]; then
  echo "Usage: ./cyberstrike.sh [--os linux|windows] [--approve] -- <command>" >&2
  exit 2
fi

if [[ "${1:-}" == "--os" ]]; then
  python3 "$BRIDGE" "$@"
else
  python3 "$AGENT" "$@"
fi
