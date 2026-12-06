.PHONY: install dev-backend dev-frontend test lint build

install:
	cd app/backend && python -m pip install -e ".[dev]"
	cd app/frontend && npm install

dev-backend:
	cd app/backend && uvicorn app.main:app --reload --port 8000

dev-frontend:
	cd app/frontend && npm run dev

test:
	cd app/backend && pytest

lint:
	cd app/backend && ruff check .

build:
	cd app/frontend && npm run build
