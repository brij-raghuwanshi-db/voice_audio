#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VENV_DIR="${ROOT_DIR}/../.venv311"

HOST="127.0.0.1"
BACKEND_PORT="8000"
FRONTEND_PORT="5173"
RELOAD="0"

usage() {
  cat <<'EOF'
Usage: scripts/webapp_start.sh [--host 127.0.0.1] [--backend-port 8000] [--frontend-port 5173] [--reload]

Starts:
  - FastAPI backend (uvicorn) on http://HOST:BACKEND_PORT
  - Vite frontend on http://HOST:FRONTEND_PORT

Logs:
  - logs/webapp_backend.log
  - logs/webapp_frontend.log

PID files:
  - .run/webapp_backend.pid
  - .run/webapp_frontend.pid
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --host)
      HOST="${2:-}"; shift 2
      ;;
    --backend-port)
      BACKEND_PORT="${2:-}"; shift 2
      ;;
    --frontend-port)
      FRONTEND_PORT="${2:-}"; shift 2
      ;;
    --reload|--dev)
      RELOAD="1"; shift
      ;;
    -h|--help)
      usage; exit 0
      ;;
    *)
      echo "Unknown argument: $1" >&2
      usage
      exit 2
      ;;
  esac
done

require_cmd() {
  if ! command -v "$1" >/dev/null 2>&1; then
    echo "Missing required command: $1" >&2
    exit 1
  fi
}

is_listening() {
  local port="$1"
  lsof -ti "tcp:${port}" >/dev/null 2>&1
}

mkdir -p "${ROOT_DIR}/.run" "${ROOT_DIR}/logs"

require_cmd python3
require_cmd lsof
require_cmd npm

echo "Starting voice_audio webapp..."
echo "  repo: ${ROOT_DIR}"
echo "  host: ${HOST}"
echo "  backend: ${BACKEND_PORT} (reload=${RELOAD})"
echo "  frontend: ${FRONTEND_PORT}"

# ---- Backend (FastAPI) ----
if is_listening "${BACKEND_PORT}"; then
  echo "Backend already listening on :${BACKEND_PORT} (skipping start)."
else
if [[ ! -d "${VENV_DIR}" ]]; then
  echo "Creating shared venv at ${VENV_DIR} ..."
  python3 -m venv "${VENV_DIR}"
  fi

  echo "Installing backend requirements..."
  "${VENV_DIR}/bin/python" -m pip install -r "${ROOT_DIR}/webapp/backend/requirements.txt" >/dev/null

  BACKEND_LOG="${ROOT_DIR}/logs/webapp_backend.log"
  BACKEND_PID_FILE="${ROOT_DIR}/.run/webapp_backend.pid"
  RELOAD_FLAG=""
  if [[ "${RELOAD}" == "1" ]]; then
    RELOAD_FLAG="--reload"
  fi

  echo "Starting backend..."
  nohup "${VENV_DIR}/bin/python" -m uvicorn webapp.backend.main:app \
    --host "${HOST}" \
    --port "${BACKEND_PORT}" \
    ${RELOAD_FLAG} \
    > "${BACKEND_LOG}" 2>&1 &
  echo $! > "${BACKEND_PID_FILE}"
fi

# ---- Frontend (Vite) ----
if is_listening "${FRONTEND_PORT}"; then
  echo "Frontend already listening on :${FRONTEND_PORT} (skipping start)."
else
  echo "Installing frontend dependencies..."
  (cd "${ROOT_DIR}/webapp/frontend" && npm install --no-fund --no-audit >/dev/null)

  FRONTEND_LOG="${ROOT_DIR}/logs/webapp_frontend.log"
  FRONTEND_PID_FILE="${ROOT_DIR}/.run/webapp_frontend.pid"

  echo "Starting frontend..."
  (cd "${ROOT_DIR}/webapp/frontend" && nohup npm run dev -- --host "${HOST}" --port "${FRONTEND_PORT}" > "${FRONTEND_LOG}" 2>&1 & echo $! > "${FRONTEND_PID_FILE}")
fi

# ---- Quick readiness checks ----
if command -v curl >/dev/null 2>&1; then
  echo "Waiting for backend health..."
  for _ in {1..30}; do
    if curl -sSf "http://${HOST}:${BACKEND_PORT}/api/health" >/dev/null 2>&1; then
      break
    fi
    sleep 0.2
  done

  echo "Waiting for frontend..."
  for _ in {1..60}; do
    if curl -sSf -o /dev/null "http://${HOST}:${FRONTEND_PORT}/" >/dev/null 2>&1; then
      break
    fi
    sleep 0.2
  done
fi

echo ""
echo "Running:"
echo "  UI:  http://${HOST}:${FRONTEND_PORT}/"
echo "  API: http://${HOST}:${BACKEND_PORT}"
echo ""
echo "Stop with:"
echo "  ${ROOT_DIR}/scripts/webapp_stop.sh --backend-port ${BACKEND_PORT} --frontend-port ${FRONTEND_PORT}"

