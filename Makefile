.PHONY: install dev test lint audits

install:
	pip install -r requirements.txt

dev:
	pip install -r requirements-dev.txt

test:
	pytest -q

lint:
	ruff check src tests scripts

audits:
	PYTHONPATH=src python scripts/run_audits.py
