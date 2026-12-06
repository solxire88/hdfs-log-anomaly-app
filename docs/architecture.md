# Architecture

```text
raw logs
   │
   ▼
data/raw ──► parsing / feature pipeline ──► data/processed
                                              │
                                              ▼
                                      notebooks + scripts
                                              │
                                              ▼
                                          models/
                                              │
                                              ▼
                              FastAPI scorer ──► React UI
```

## Components

- **Frontend** (`app/frontend/`): React + Vite single-page UI. Sends log lines to the API and renders the verdict, score, and reasons.
- **API** (`app/backend/`): FastAPI service. `POST /api/predict` validates input and delegates to a scorer.
- **Scorer** (`app/backend/app/services/scorer.py`): current heuristic baseline. Replace this module with a model loader / inference service without changing the HTTP contract.
- **Data** (`data/`): untracked working area split into raw, interim, processed, and samples.
- **Models** (`models/`): untracked artifacts plus model cards.
- **Notebooks** (`notebooks/`): exploration and experiments. Production logic belongs in the backend or scripts.

## API contract

`POST /api/predict` accepts `{ "lines": string[] }` and returns:

```json
{
  "is_anomaly": true,
  "score": 0.73,
  "model": "heuristic-v1",
  "reasons": ["1 error-like line(s)"]
}
```

Keep this shape stable when swapping scorers so the frontend does not need changes.

## Future work

- Replace the heuristic with a model-backed scorer.
- Add request size limits and structured logging.
- Persist prediction feedback for evaluation.
- Add deployment configuration once the target environment is known.
