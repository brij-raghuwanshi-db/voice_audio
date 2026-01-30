## voice_audio UI (local webapp)

This folder contains a small local web UI:

- **Backend**: FastAPI (`webapp/backend`) — accepts a WAV upload and returns extracted features + rule-based interpretations.
- **Frontend**: React + Vite (`webapp/frontend`) — waveform, timeline charts, feature explorer, findings highlights.

### Backend (FastAPI)

From repo root:

```bash
python3 -m venv ../.venv311
source ../.venv311/bin/activate
../.venv311/bin/python -m pip install -r webapp/backend/requirements.txt
../.venv311/bin/uvicorn webapp.backend.main:app --reload --port 8000
```

Health check: `GET /api/health`

### Persistence (optional, local)

By default the backend will **store** each analysis (features + findings + evidence overlays) as JSON under:

- `webapp/backend_store/<analysis_id>/analysis.json`

Note: `webapp/backend_store/` is intentionally kept out of version control (see `.gitignore`).

Endpoints:

- `GET /api/analyses` (list)
- `GET /api/analyses/{analysis_id}` (fetch one)

Disable per-request by calling `/api/analyze?...&persist=false` or unchecking “Store analysis on backend” in the UI.

### Frontend (React)

From repo root:

```bash
cd webapp/frontend
npm install
npm run dev
```

Open the UI at `http://localhost:5173`.

### Start/stop scripts (recommended)

From repo root:

```bash
chmod +x scripts/webapp_start.sh scripts/webapp_stop.sh
./scripts/webapp_start.sh
./scripts/webapp_stop.sh
```

Notes:
- Logs are written to `logs/webapp_backend.log` and `logs/webapp_frontend.log`
- PID files are written to `.run/`


