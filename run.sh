#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if [[ ! -x .venv/bin/python ]]; then
  if command -v uv >/dev/null; then uv venv --python 3.12 .venv
  else python3 -m venv .venv; fi
fi
PY=.venv/bin/python
if [[ ! -e .venv/.ready || requirements.txt -nt .venv/.ready ]]; then
  if command -v uv >/dev/null; then uv pip install --python "$PY" -r requirements.txt
  else "$PY" -m pip install -r requirements.txt; fi
  touch .venv/.ready
fi
"$PY" -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 &
pid=$!
trap 'kill "$pid" 2>/dev/null || true' EXIT
ready=0
for i in {1..30}; do
  kill -0 "$pid" 2>/dev/null || exit 1
  if "$PY" -c 'import urllib.request; urllib.request.urlopen("http://127.0.0.1:8000/api/health", timeout=1)' 2>/dev/null; then ready=1; break; fi
  sleep 1
done
[[ "$ready" == 1 ]] || { echo "Backend did not start."; exit 1; }
echo "DevPilot: http://localhost:8501 • API: http://127.0.0.1:8000/docs"
"$PY" -m streamlit run frontend/app.py --server.address 127.0.0.1 --server.port 8501
