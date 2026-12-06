# Scripts

Put repeatable workflows here: parsing, feature generation, training, evaluation, and model export.

Guidelines:

- One script per job, runnable from the repo root.
- Accept paths and hyperparameters as CLI arguments; do not hardcode machine-specific paths.
- Write outputs to `data/processed/` or `models/`.
- Keep the training command in the model card so results are reproducible.
