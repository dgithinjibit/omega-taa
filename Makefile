PYTHON ?= .venv/bin/python

.PHONY: lint test frontend-build ci

lint:
	$(PYTHON) -m ruff check backend tests scripts
	$(PYTHON) -m ruff format --check backend tests scripts
	npm run lint

test:
	$(PYTHON) -m pytest -q

frontend-build:
	npm run build

ci: lint test frontend-build
