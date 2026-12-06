# Models

Trained artifacts are ignored by git. Keep this folder for local checkpoints and exported models.

For each exported model, add a short model card covering:

- model name and version
- training data snapshot or fingerprint
- feature list and preprocessing steps
- evaluation metrics and threshold
- training command
- intended use and known limitations

The API's default scorer is a heuristic baseline in `app/backend/app/services/scorer.py`. Replace it with a model-backed scorer once an artifact and model card exist.
