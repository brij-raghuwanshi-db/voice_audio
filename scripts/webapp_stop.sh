#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

BACKEND_PORT="8000"
FRONTEND_PORT="5173"

usage() {
  cat <<'EOF'
Usage: scripts/webapp_stop.sh [--backend-port 8000] [--frontend-port 5173]

Stops the voice_audio webapp by:
  - killing PIDs from .run/ (if present)
  - then killing anything listening on the ports (fallback)
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --backend-port)
      BACKEND_PORT="${2:-}"; shift 2
      ;;
    --frontend-port)
      FRONTEND_PORT="${2:-}"; shift 2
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

kill_pid_file() {
  local pid_file="$1"
  if [[ -f "${pid_file}" ]]; then
    local pid
    pid="$(cat "${pid_file}" 2>/dev/null || true)"
    if [[ -n "${pid}" ]]; then
      kill "${pid}" >/dev/null 2>&1 || true
      sleep 0.2
      kill -9 "${pid}" >/dev/null 2>&1 || true
    fi
    rm -f "${pid_file}" >/dev/null 2>&1 || true
  fi
}

kill_listeners_on_port() {
  local port="$1"
  local pids
  pids="$(lsof -ti "tcp:${port}" 2>/dev/null || true)"
  if [[ -n "${pids}" ]]; then
    # lsof output can be multi-line; iterate safely.
    while read -r pid; do
      [[ -z "${pid}" ]] && continue
      kill "${pid}" >/dev/null 2>&1 || true
    done <<< "${pids}"
    sleep 0.3
    pids="$(lsof -ti "tcp:${port}" 2>/dev/null || true)"
    if [[ -n "${pids}" ]]; then
      while read -r pid; do
        [[ -z "${pid}" ]] && continue
        kill -9 "${pid}" >/dev/null 2>&1 || true
      done <<< "${pids}"
    fi
  fi
}

require_cmd lsof

echo "Stopping voice_audio webapp..."

kill_pid_file "${ROOT_DIR}/.run/webapp_backend.pid"
kill_pid_file "${ROOT_DIR}/.run/webapp_frontend.pid"

kill_listeners_on_port "${BACKEND_PORT}"
kill_listeners_on_port "${FRONTEND_PORT}"

echo "Stopped."
echo "  backend_port=${BACKEND_PORT} listeners: $(lsof -ti "tcp:${BACKEND_PORT}" 2>/dev/null | tr '\n' ' ')"
echo "  frontend_port=${FRONTEND_PORT} listeners: $(lsof -ti "tcp:${FRONTEND_PORT}" 2>/dev/null | tr '\n' ' ')"

