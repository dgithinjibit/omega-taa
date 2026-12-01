#!/usr/bin/env bash
set -euo pipefail

project_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$project_root"

if [[ ! -f .env ]]; then
  echo "Missing .env. Copy .env.example to .env and configure it before starting." >&2
  exit 1
fi

if ! command -v node >/dev/null 2>&1 || ! command -v npm >/dev/null 2>&1; then
  echo "Node.js and npm are required to start the frontend." >&2
  exit 1
fi

python_cmd="${PYTHON:-}"
if [[ -z "$python_cmd" ]]; then
  for candidate in python3.12 python3.11 python3 python; do
    if command -v "$candidate" >/dev/null 2>&1; then
      python_cmd="$candidate"
      break
    fi
  done
fi

if [[ -z "$python_cmd" ]] || ! command -v "$python_cmd" >/dev/null 2>&1; then
  echo "Python 3.11 or 3.12 is required. Set PYTHON to its executable if needed." >&2
  exit 1
fi

if ! "$python_cmd" -c 'import sys; raise SystemExit(0 if sys.version_info[:2] in ((3, 11), (3, 12)) else 1)'; then
  echo "Hyperon 0.2.10 requires Python 3.11 or 3.12." >&2
  exit 1
fi

if [[ ! -d .venv ]]; then
  echo "Creating Python virtual environment..."
  "$python_cmd" -m venv .venv
fi

if ! .venv/bin/python -c 'import sys; raise SystemExit(0 if sys.version_info[:2] in ((3, 11), (3, 12)) else 1)'; then
  echo "The existing .venv uses an unsupported Python version. Recreate it with Python 3.11 or 3.12." >&2
  exit 1
fi

echo "Installing backend requirements (including Hyperon)..."
.venv/bin/python -m pip install -r backend/requirements.txt

if [[ ! -d node_modules || ! -f node_modules/.package-lock.json ||
  package.json -nt node_modules/.package-lock.json ||
  package-lock.json -nt node_modules/.package-lock.json ]]; then
  echo "Installing frontend dependencies..."
  npm ci
fi

backend_pid=""
frontend_pid=""
backend_port="${BACKEND_PORT:-8000}"
frontend_port="${FRONTEND_PORT:-5173}"
cleanup() {
  trap - EXIT
  if [[ -n "$backend_pid" ]]; then
    kill "$backend_pid" 2>/dev/null || true
    wait "$backend_pid" 2>/dev/null || true
  fi
  if [[ -n "$frontend_pid" ]]; then
    kill "$frontend_pid" 2>/dev/null || true
    wait "$frontend_pid" 2>/dev/null || true
  fi
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

echo "Starting backend at http://127.0.0.1:${backend_port} and frontend at http://127.0.0.1:${frontend_port}"
.venv/bin/python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port "$backend_port" &
backend_pid=$!
EDUCATION_API_URL="http://127.0.0.1:${backend_port}" \
  ./node_modules/.bin/vite --host 127.0.0.1 --port "$frontend_port" --strictPort &
frontend_pid=$!

set +e
wait -n "$backend_pid" "$frontend_pid"
status=$?
set -e
exit "$status"
