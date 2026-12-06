# AGENTS.md

Web app scaffold for scoring HDFS-style log lines. FastAPI backend, React + Vite frontend. No data or model artifacts are committed.

## Commands

```bash
# Backend (from app/backend)
python -m pip install -e ".[dev]"
uvicorn app.main:app --reload --port 8000
pytest
ruff check .

# Frontend (from app/frontend)
npm install
npm run dev
npm run build

# From repo root
make test
make lint
```

## Layout

- `app/backend/app/main.py` — FastAPI entrypoint; routes under `/api`.
- `app/backend/app/services/scorer.py` — heuristic baseline. Replace without changing the API contract.
- `app/backend/tests/` — API tests.
- `app/frontend/src/` — React UI; Vite proxies `/api` to port 8000.
- `data/{raw,interim,processed,samples}/` — untracked data workspace.
- `models/` — untracked model artifacts and model cards.
- `scripts/` and `notebooks/` — training/exploration; keep production logic out of notebooks.

## Conventions

- Keep `POST /api/predict` response shape stable: `is_anomaly`, `score`, `model`, `reasons`.
- Data and models are gitignored; only `.gitkeep` and README files are tracked.
- Use `random_state=42` in experiments for reproducibility.
- Do not hardcode machine-specific paths in scripts; accept CLI arguments.
