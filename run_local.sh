#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "== SlimeSignals: local dev runner =="

need_cmd() {
  command -v "$1" >/dev/null 2>&1 || { echo "Missing: $1"; exit 1; }
}

need_cmd docker
need_cmd node
need_cmd npm

# Optional but recommended: keep Docker usage low.
echo
echo "Step 1/5: Cleaning Docker cruft (safe) ..."
docker system prune -af >/dev/null || true
docker volume prune -f >/dev/null || true
echo "✓ Docker cleaned"

# Swap helper (requires sudo). We only run if swap < 8G.
echo
echo "Step 2/5: Checking swap ..."
SWAP_MB=$(free -m | awk '/Swap:/ {print $2}')
if [ "${SWAP_MB:-0}" -lt 8000 ]; then
  echo "Swap is ${SWAP_MB}MB (< 8000MB)."
  echo "Creating/upgrading swap to 8G requires sudo. You'll be prompted if needed."
  if command -v sudo >/dev/null 2>&1; then
    sudo bash "$ROOT_DIR/scripts/setup_swap_8g.sh" || true
  else
    echo "sudo not available; skipping swap setup."
  fi
else
  echo "✓ Swap is ${SWAP_MB}MB"
fi

echo
echo "Step 3/5: Starting backend (Docker) ..."
cd "$ROOT_DIR"
cp -n .env.example .env || true
docker compose up --build -d backend
echo "✓ Backend running on http://localhost:8000 (docs: /docs)"

echo
echo
echo "Step 4/6: Writing viewer env (host) ..."
cat > "$ROOT_DIR/viewer/.env.local" <<EOF
VITE_BACKEND_HTTP_URL=http://localhost:8000
VITE_BACKEND_WS_URL=ws://localhost:8000
EOF
export VITE_BACKEND_HTTP_URL="http://localhost:8000"
export VITE_BACKEND_WS_URL="ws://localhost:8000"
echo "✓ viewer/.env.local written"

echo
echo "Step 5/6: Installing viewer deps (host) ..."
cd "$ROOT_DIR/viewer"
if [ ! -d node_modules ]; then
  npm install
fi
echo "✓ Viewer deps ready"

echo
echo
echo "Step 6/6: Running viewer (host) ..."
echo "Open: http://localhost:5173"
echo "Press Ctrl+C to stop viewer.
To stop EVERYTHING: run `bash stop_local.sh`."
npm run dev
