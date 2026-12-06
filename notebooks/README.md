# Notebooks

## Goal

Build a **block-level anomaly detector** using either:

- **Unsupervised** — train without labels and flag blocks that look unusual.
- **Semi-supervised** — train only on normal blocks and flag blocks that deviate from normal behavior.

Labels are used for evaluation and for the stratified train/test split. They are **not** used to fit the unsupervised model. There are no LLM comparisons in this project.

## Workflow

| Notebook | What it does | Main output |
|---|---|---|
| `01_load_data.ipynb` | Loads every file, checks that block IDs align, normalizes labels, and creates one canonical table. | `data/processed/blocks.parquet` |
| `02_eda.ipynb` | Explores class balance, block size, event frequencies, and correlations, then builds the candidate feature table. | `data/processed/features.parquet` |
| `03_train_test_split.ipynb` | Creates an 80/20 stratified holdout split and a normal-only training view. | `data/processed/train.parquet`, `data/processed/test.parquet` |
| `04_modelling.ipynb` | Compares an unsupervised Isolation Forest with a semi-supervised normal-only Isolation Forest. | `data/processed/model_scores.parquet` |
| `05_final_model.ipynb` | Retrains the chosen approach, evaluates once on the holdout set, and exports the artifact. | `models/final_model.joblib`, schema, metrics |

## Model input and output

### Input

The model consumes **one numeric feature vector per block**. Raw log lines must first be converted into event counts and engineered features.

Planned baseline input:

| Feature group | Columns | Meaning |
|---|---|---|
| Event counts | `E1` … `E29` | Number of times each event type appears in the block |
| Block size | `total_events` | Sum of all event counts |
| Event variety | `unique_events` | Number of event types present |
| Short block | `short_block` | 1 when `total_events < 10` |
| Error signals | `error_event_count`, `has_error_event` | Count/presence of events whose template mentions an error, exception, failure, timeout, or interruption |

Example input for one block:

```json
{
  "E1": 0,
  "E2": 1,
  "E3": 7,
  "E4": 0,
  "E5": 3,
  "E6": 2,
  "E7": 0,
  "E8": 0,
  "E9": 2,
  "E10": 0,
  "E11": 3,
  "E12": 0,
  "E13": 0,
  "E14": 0,
  "E15": 0,
  "E16": 0,
  "E17": 0,
  "E18": 0,
  "E19": 0,
  "E20": 0,
  "E21": 0,
  "E22": 1,
  "E23": 0,
  "E24": 0,
  "E25": 0,
  "E26": 3,
  "E27": 0,
  "E28": 0,
  "E29": 0,
  "total_events": 22,
  "unique_events": 8,
  "short_block": 0,
  "error_event_count": 0,
  "has_error_event": 0
}
```

The exact final feature order is saved by `05_final_model.ipynb` in `models/feature_schema.json`.

### Output

The model returns an anomaly score and a binary flag. Higher score = more anomalous.

```json
{
  "anomaly_score": 0.91,
  "is_anomaly": true,
  "threshold": 0.65,
  "model": "isolation-forest-semi-supervised-v1"
}
```

Isolation Forest's `decision_function` returns lower values for anomalies, so the notebook must negate or normalize it before reporting `anomaly_score`. The exported artifact must preserve the same score direction.

## How the pieces fit

1. **Load** the event matrix and labels; keep `BlockId` for joins and leakage checks.
2. **Explore and build features** — find which events and block shapes differ, then save the candidate feature table.
3. **Split** 80/20 with stratification so the test set has the same anomaly rate.
4. **Model**:
   - Unsupervised: fit Isolation Forest on all training blocks, no labels.
   - Semi-supervised: fit Isolation Forest only on normal training blocks.
5. **Finalize**: choose the threshold on training/validation data, retrain, then evaluate once on the test set.

## Rules

- Never use `Type` as a feature; it encodes the anomaly label.
- Never fit on the test set or tune the threshold on it.
- Keep `BlockId` out of the feature matrix, but use it to verify no train/test overlap.
- Save `feature_schema.json` with the model; inference must use the same feature order.
- Keep notebooks top-to-bottom runnable and clear outputs before committing.
- Move stable logic into `scripts/` or `app/backend/` once it stops changing.
