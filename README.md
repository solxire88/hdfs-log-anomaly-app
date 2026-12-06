# HDFS Log Anomaly App

[![CI](https://github.com/solxire88/hdfs-log-anomaly-app/actions/workflows/ci.yml/badge.svg)](https://github.com/solxire88/hdfs-log-anomaly-app/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115%2B-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React 18](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=white)](https://react.dev/)

A full-stack starter for detecting anomalous HDFS log blocks. The FastAPI backend scores batches of log lines; the React frontend provides a paste-or-upload workflow and explains each verdict.

> **Status:** early scaffold. The API ships with a transparent heuristic scorer so the app works end to end. A trained model can be dropped in without changing the HTTP contract.

## Highlights

- **Batch scoring** — paste log lines or load a `.log` / `.txt` file.
- **Explainable output** — verdict, anomaly score, and human-readable reasons.
- **Typed API** — Pydantic validation, OpenAPI docs at `/docs`.
- **Swappable scorer** — replace one module with a model-backed implementation.
- **Tested and checked** — API tests, Ruff, frontend production build, GitHub Actions.
- **Data-ready layout** — raw, interim, processed, and sample data directories.

## Architecture

```text
┌─────────────┐      /api       ┌──────────────┐      ┌──────────────┐
│ React + Vite│ ──────────────► │    FastAPI   │ ───► │    Scorer    │
│   browser   │ ◄────────────── │   backend    │      │ heuristic or │
└─────────────┘   JSON result   └──────────────┘      │ trained model│
                                                       └──────────────┘
```

## Project layout

```text
.
├── app/
│   ├── backend/                 FastAPI service
│   │   ├── app/
│   │   │   ├── api/routes.py    HTTP endpoints
│   │   │   ├── services/        scoring logic
│   │   │   ├── config.py        environment settings
│   │   │   ├── schemas.py       request/response models
│   │   │   └── main.py          application entrypoint
│   │   └── tests/               API tests
│   └── frontend/                React + Vite UI
├── data/
│   ├── raw/                     uploaded inputs, not committed
│   ├── interim/                 intermediate artifacts, not committed
│   ├── processed/               model-ready outputs, not committed
│   └── samples/                 small shareable examples, not committed
├── notebooks/                   exploration and experiments
├── models/                      trained artifacts and model cards
├── scripts/                     data, training, and export scripts
├── docs/                        architecture notes
└── .github/workflows/           CI
```

## Quick start

### Prerequisites

- Python 3.10+
- Node.js 20.19+ (Vite 8 requirement) and npm
- `curl` and `unzip` if you want to download the dataset

### 1. Clone

```bash
git clone https://github.com/solxire88/hdfs-log-anomaly-app.git
cd hdfs-log-anomaly-app
```

### 2. Get the data

The full dataset is not stored in this repository. Download it into `data/raw/`:

```bash
bash scripts/download_data.sh
```

Or manually:

```bash
mkdir -p data/raw
curl -fL 'https://zenodo.org/records/8196385/files/HDFS_v1.zip' \
  -o data/raw/HDFS_v1.zip
unzip -q data/raw/HDFS_v1.zip -d data/raw
```

- Dataset record: <https://zenodo.org/records/8196385>
- Direct download: <https://zenodo.org/records/8196385/files/HDFS_v1.zip>

After extraction:

| File | Size | Contents |
|---|---:|---|
| `data/raw/HDFS.log` | ~1.5 GB | 11.2M raw log lines |
| `data/raw/preprocessed/anomaly_label.csv` | ~18 MB | 575K block labels (`BlockId`, `Label`) |
| `data/raw/preprocessed/HDFS.log_templates.csv` | small | Extracted log templates |
| `data/raw/preprocessed/Event_*.csv` | ~180 MB | Event traces and occurrence matrices |

`data/raw/*` is gitignored. Keep the archive or extracted files local; do not commit them.

### 3. Start the backend

```bash
cd app/backend
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
uvicorn app.main:app --reload --port 8000
```

- API root: <http://localhost:8000>
- Swagger UI: <http://localhost:8000/docs>

### 4. Start the frontend

In a second terminal:

```bash
cd app/frontend
npm install
npm run dev
```

Open <http://localhost:5173>. Vite proxies `/api` to `http://localhost:8000`.

### 5. Run checks

```bash
make test          # backend tests
make lint          # Ruff
make build         # frontend production build
```

## Notebooks

Five starter notebooks outline the analysis workflow. They contain only a title and a task list; add code as you work through them.

1. `01_load_data.ipynb` — load files, verify block IDs, normalize labels.
2. `02_eda.ipynb` — inspect class balance, block shape, and event signals.
3. `03_train_test_split.ipynb` — create an 80/20 stratified holdout split.
4. `04_modelling.ipynb` — compare unsupervised and semi-supervised Isolation Forests.
5. `05_final_model.ipynb` — retrain, evaluate once, export the final artifact.

Start Jupyter from the repo root:

```bash
jupyter lab notebooks
```

See [`notebooks/README.md`](notebooks/README.md) for the workflow, model input/output examples, and modeling rules.

Move stable logic into `scripts/` or `app/backend/` once it stops changing.

## Modeling approach

The target is a **block-level anomaly detector**:

- **Unsupervised** — fit on all training blocks without labels.
- **Semi-supervised** — fit only on normal training blocks.

Labels are used for the stratified split and evaluation, not for fitting the unsupervised model. `Type` is excluded because it encodes the anomaly label.

## API

### `GET /api/health`

```json
{
  "status": "ok",
  "model": "heuristic-v1"
}
```

### `POST /api/predict`

Request:

```bash
curl -X POST http://localhost:8000/api/predict \
  -H 'Content-Type: application/json' \
  -d '{
    "lines": [
      "2026-01-01 10:00:00 INFO transfer started",
      "2026-01-01 10:00:01 ERROR transfer failed"
    ]
  }'
```

Response:

```json
{
  "is_anomaly": true,
  "score": 0.713,
  "model": "heuristic-v1",
  "reasons": ["1 error-like line(s)"]
}
```

Input is limited to 5,000 lines per request. Blank lines are ignored; a request with no non-empty lines returns `422`.

## Configuration

Backend variables can be set in the environment or `app/backend/.env`:

| Variable | Default | Purpose |
|---|---|---|
| `APP_ENV` | `development` | Runtime environment label |
| `ALLOWED_ORIGINS` | `http://localhost:5173` | Comma-separated CORS origins |
| `MODEL_PATH` | `../../models/model.joblib` | Model artifact path for the future scorer |

Frontend:

| Variable | Default | Purpose |
|---|---|---|
| `VITE_API_BASE` | empty | Absolute API base; leave empty when using the Vite proxy |

## Current model status

The current scorer (`app/backend/app/services/scorer.py`) is a deterministic **heuristic baseline**:

- counts error-like and warning lines
- adds a small length adjustment
- returns a score in `[0, 1]` and a verdict at `0.5`

It is intentionally simple and fully explainable. It is **not** a trained anomaly detector.

To plug in a model:

1. Export the artifact to `models/` and document it in `models/README.md`.
2. Replace `HeuristicScorer.score()` with model inference.
3. Keep the response shape: `is_anomaly`, `score`, `model`, `reasons`.
4. Add tests for happy path, empty input, and model-load failure.

## Development workflow

- Run notebooks from top to bottom; keep large outputs out of git.
- Put reusable logic in `app/backend/` or `scripts/`, not only in notebooks.
- Write generated data to `data/processed/` or `models/`, never beside source files.
- Use `random_state=42` in experiments for reproducibility.
- Keep `POST /api/predict` backward compatible for the frontend.

## Roadmap

- [ ] Replace heuristic with a trained model and model card.
- [ ] Add batch CSV/JSON upload endpoint.
- [ ] Persist predictions and collect reviewer feedback.
- [ ] Add Docker/deployment configuration once the target environment is known.
- [ ] Add end-to-end tests for the frontend.

## Data citation

The dataset used by this project is the HDFS log dataset distributed by Loghub:

- **Record:** <https://zenodo.org/records/8196385>
- **Archive:** <https://zenodo.org/records/8196385/files/HDFS_v1.zip>
- **Loghub project:** <https://github.com/logpai/loghub>

Please follow the dataset's terms when redistributing or publishing derived artifacts. The dataset is not included in this repository.
