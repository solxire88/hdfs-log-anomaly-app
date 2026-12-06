# Data

This directory holds local working data. Contents are gitignored; only `.gitkeep` files and this README are tracked.

| Folder | Purpose | Tracked |
|---|---|---|
| `raw/` | Immutable inputs as received. Never edit in place. | No |
| `interim/` | Intermediate outputs from cleaning or parsing. | No |
| `processed/` | Model-ready tables or feature matrices. | No |
| `samples/` | Small, non-sensitive examples for tests and demos. | No |

Download the HDFS dataset used by this project:

```bash
bash scripts/download_data.sh
```

See the root [`README.md`](../README.md) for the dataset links and expected file sizes.

Conventions:

- Keep a stable filename for each pipeline stage so scripts and notebooks can reference it.
- Record schema changes in `docs/` or next to the generating script.
- Do not commit credentials, personal data, or large artifacts.
- If a sample is safe to share, keep it small and document how it was produced.
