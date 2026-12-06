# Data

This directory is intentionally empty except for `.gitkeep` files. Data is not committed.

| Folder | Purpose | Tracked |
|---|---|---|
| `raw/` | Immutable inputs as received. Never edit in place. | No |
| `interim/` | Intermediate outputs from cleaning or parsing. | No |
| `processed/` | Model-ready tables or feature matrices. | No |
| `samples/` | Small, non-sensitive examples for tests and demos. | No |

Conventions:

- Keep a stable filename for each pipeline stage so scripts and notebooks can reference it.
- Record schema changes in `docs/` or next to the generating script.
- Do not commit credentials, personal data, or large artifacts.
- If a sample is safe to share, keep it small and document how it was produced.
