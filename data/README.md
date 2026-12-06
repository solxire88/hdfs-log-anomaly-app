# Data

## Overview

This project uses a block-level HDFS log dataset. HDFS writes files as blocks, and each block produces a sequence of log lines. A block is labeled **normal** or **anomalous** based on whether its lifecycle completed successfully.

| Property | Value |
|---|---:|
| Blocks | 575,061 |
| Raw log lines | 11,175,629 |
| Normal blocks | 558,223 |
| Anomalous blocks | 16,838 |
| Anomaly rate | 2.93% |
| Event types | 29 |

Dataset source: <https://zenodo.org/records/8196385>  
Archive: <https://zenodo.org/records/8196385/files/HDFS_v1.zip>

The data is **not committed**. Download it with:

```bash
bash scripts/download_data.sh
```

## Directory layout

| Folder | Purpose | Committed |
|---|---|---|
| `raw/` | Original archive and extracted files. Never edit in place. | No |
| `interim/` | Parsed or partially cleaned data. | No |
| `processed/` | Model-ready tables created by notebooks. | No |
| `samples/` | Small, shareable examples for tests/demos. | No |

## Files in `data/raw/`

| File | Size | What it contains | Used by |
|---|---:|---|---|
| `HDFS.log` | ~1.5 GB | 11.2M raw log lines. Each line contains a `blk_*` block ID. | Optional parsing in `01_load_data.ipynb`; not needed for the simple event-count model |
| `preprocessed/anomaly_label.csv` | ~18 MB | `BlockId,Label` with `Normal` / `Anomaly` for all 575,061 blocks. | Label validation, train/test split, evaluation |
| `preprocessed/Event_occurrence_matrix.csv` | ~51 MB | One row per block: `BlockId`, `Label`, `Type`, and counts `E1`–`E29`. **Main modeling table.** | Notebooks 01–05 |
| `preprocessed/Event_traces.csv` | ~120 MB | One row per block: event sequence in `Features`, per-step `TimeInterval`, and `Latency`. | Optional sequence/timing analysis in EDA |
| `preprocessed/HDFS.log_templates.csv` | ~2 KB | `EventId,EventTemplate`; maps `E1`–`E29` to log message templates. | Feature engineering, especially error-event detection |
| `preprocessed/HDFS.npz` | ~51 MB | NumPy arrays: `x_data` (event-ID lists per block) and `y_data` (0 = normal, 1 = anomalous). | Optional fast sequence loading |
| `README.md` | small | Original dataset notes and citation. | Reference |
| `HDFS_v1.zip` | ~178 MB | Original downloaded archive. | Re-extraction only |

### `Event_occurrence_matrix.csv`

This is the simplest table to model:

- `BlockId` — unique block identifier; join key across files.
- `Label` — `Success` (normal) or `Fail` (anomalous).
- `Type` — failure subtype for anomalous blocks; blank/NaN for normal blocks.
- `E1` … `E29` — how many times each event type occurred in that block.

The original dataset uses `Success`/`Fail`; `anomaly_label.csv` uses `Normal`/`Anomaly`. They describe the same split:

| Meaning | Matrix/traces | `anomaly_label.csv` | `HDFS.npz` |
|---|---|---|---|
| Normal | `Success` | `Normal` | `0` |
| Anomalous | `Fail` | `Anomaly` | `1` |

**Do not use `Type` as a feature.** It is populated only for anomalies and would leak the label.

### `Event_traces.csv`

Useful if you want sequence or timing features:

- `Features` — ordered event IDs for the block, e.g. `[E5,E22,E5,...]` (stored as text).
- `TimeInterval` — per-step time intervals (stored as text).
- `Latency` — dataset-provided block latency value.

For the first model, event counts from `Event_occurrence_matrix.csv` are enough.

### `HDFS.npz`

Convenience arrays for sequence models:

```python
import numpy as np

data = np.load("data/raw/preprocessed/HDFS.npz", allow_pickle=True)
sequences = data["x_data"]   # object array; each item is a list like ["E5", "E22", ...]
labels = data["y_data"]      # int array; 0 = normal, 1 = anomalous
```

## Data flow

```text
HDFS.log
   │  (optional parsing)
   ▼
HDFS.log_templates.csv ──► Event_traces.csv ──► Event_occurrence_matrix.csv
                                                        │
                                                        ▼
                                        data/processed/features.parquet
                                                        │
                                                        ▼
                                          train/test split + model
```

## Files the notebooks will create

These are generated locally and gitignored.

| File | Created by | Purpose |
|---|---|---|
| `data/processed/blocks.parquet` | `01_load_data.ipynb` | Canonical joined block table |
| `data/processed/features.parquet` | `02_eda.ipynb` | Candidate feature table |
| `data/processed/train.parquet` | `03_train_test_split.ipynb` | Training rows |
| `data/processed/test.parquet` | `03_train_test_split.ipynb` | Held-out rows |
| `data/processed/model_scores.parquet` | `04_modelling.ipynb` | Test-set scores from compared models |
| `models/final_model.joblib` | `05_final_model.ipynb` | Exported model |
| `models/feature_schema.json` | `05_final_model.ipynb` | Exact feature order |
| `models/metrics.json` | `05_final_model.ipynb` | Final threshold and metrics |

## Rules

- Keep `raw/` immutable; write derived files to `interim/` or `processed/`.
- Never commit the dataset or model artifacts.
- Use `BlockId` to check joins and prevent train/test leakage.
- Use labels for evaluation and stratification, not for fitting an unsupervised model.
- For the semi-supervised experiment, fit only on normal training blocks.
