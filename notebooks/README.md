# Notebooks

Exploration and model training notebooks live here.

Conventions:

- Prefix with a two-digit stage number, for example `01_explore.ipynb`, `02_features.ipynb`.
- Keep notebooks runnable from top to bottom. Avoid relying on cells executed out of order.
- Do not commit large outputs or data files.
- Move stable, reusable logic into `app/backend/` or `scripts/`; notebooks should call that code rather than duplicate it.
- Store generated artifacts under `data/processed/` or `models/`, not beside the notebook.
