# HDFS Log Anomaly App

Web app for scoring batches of HDFS-style log lines with an anomaly detection API.

> **Status:** scaffold. The API currently ships a transparent heuristic scorer so the end-to-end flow works. Swap `app/backend/app/services/scorer.py` for a trained model when one is ready.

## Structure

```text
.
├── app/
│   ├── backend/          FastAPI service
│   │   ├── app/
│   │   │   ├── api/      HTTP routes
│   │   │   ├── services/ scoring logic
│   │   │   └── main.py   application entrypoint
│   │   └── tests/
│   └── frontend/         React + Vite UI
├── data/
│   ├── raw/              immutable inputs (not committed)
│   ├── interim/          intermediate artifacts (not committed)
│   ├── processed/        model-ready outputs (not committed)
│   └── samples/          small, shareable examples (not committed)
├── notebooks/            exploration and training notebooks
├── models/               trained artifacts and model cards (not committed)
├── scripts/              training, export, and maintenance scripts
├── docs/                 architecture and operational notes
└── .github/workflows/    CI
```

## Quick start

### Backend

```bash
cd app/backend
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
uvicorn app.main:app --reload --port 8000
```

- API: <http://localhost:8000>
- Interactive docs: <http://localhost:8000/docs>

### Frontend

```bash
cd app/frontend
npm install
npm run dev
```

Open <http://localhost:5173>. Vite proxies `/api` to `http://localhost:8000`.

### Tests

```bash
make test
```

## API

### `GET /api/health`

```json
{ "status": "ok", "model": "heuristic-v1" }
```

### `POST /api/predict`

Request:

```json
{
  "lines": [
    "2026-01-01 10:00:00 INFO starting transfer",
    "2026-01-01 10:00:01 ERROR transfer failed"
  ]
}
```

Response:

```json
{
  "is_anomaly": true,
  "score": 0.73,
  "model": "heuristic-v1",
  "reasons": ["1 error-like line(s)"]
}
```

## Data

No data or model artifacts are committed. Put inputs under `data/raw/`, derived files under `data/interim/` or `data/processed/`, and small shareable examples under `data/samples/`. See [`data/README.md`](data/README.md).

## Suggested next additions

- `models/` — keep model artifacts plus a short model card (version, features, metrics, training command).
- `scripts/` — one command per workflow: `train.py`, `evaluate.py`, `export_model.py`.
- `docs/` — API contract, data schema, and deployment notes.
- `.github/workflows/` — run backend tests and a frontend build on every push.
- `app/backend/app/services/` — replace the heuristic scorer with a model-backed scorer.
- `deploy/` or `docker/` — only when deployment targets are known; avoid adding it speculatively.
