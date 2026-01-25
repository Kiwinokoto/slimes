#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

echo "== SlimeSignals: stopping local services =="

# Stop backend container
docker compose down || true

# Stop any vite dev server on 5173 started by npm (best-effort)
if command -v lsof >/dev/null 2>&1; then
  PIDS=$(lsof -t -i:5173 2>/dev/null || true)
  if [ -n "${PIDS:-}" ]; then
    echo "Killing processes on port 5173: $PIDS"
    kill $PIDS || true
  fi
else
  echo "lsof not found; if viewer is still running, stop it with Ctrl+C in its terminal."
fi

echo "Done."
