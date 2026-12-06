# Notebooks

Starter notebooks for the analysis workflow. Each one currently contains a title and a task list; add code as you work.

| Notebook | Purpose |
|---|---|
| `01_data_audit.ipynb` | Inspect labels, block sizes, and event anomaly rates. |
| `02_feature_engineering.ipynb` | Build and save the model-ready feature table. |
| `03_modeling.ipynb` | Train, evaluate, and export a baseline detector. |

Conventions:

- Keep notebooks runnable from top to bottom.
- Clear outputs before committing.
- Store generated artifacts under `data/processed/` or `models/`.
- Move stable logic into `scripts/` or `app/backend/`.
