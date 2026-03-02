PYTHON ?= python3
VENV ?= .venv

.PHONY: venv install install-dev run test lint format scan-examples docker-build ci-local

venv:
	$(PYTHON) -m venv $(VENV)

install: venv
	. $(VENV)/bin/activate && python -m pip install --upgrade pip && pip install -r requirements.txt

install-dev: venv
	. $(VENV)/bin/activate && python -m pip install --upgrade pip && pip install -r requirements-dev.txt

run:
	. $(VENV)/bin/activate && python -m app.main

test:
	. $(VENV)/bin/activate && pytest

lint:
	. $(VENV)/bin/activate && ruff check app tests scripts
	. $(VENV)/bin/activate && ruff format --check app tests scripts

format:
	. $(VENV)/bin/activate && ruff format app tests scripts

scan-examples:
	. $(VENV)/bin/activate && python scripts/scan_project.py --input examples --output data/reports/examples-report.json --project-name examples

docker-build:
	docker build -t blockchain-compliance-scanner .

ci-local:
	. $(VENV)/bin/activate && python -m compileall app tests scripts
	. $(VENV)/bin/activate && ruff check app tests scripts
	. $(VENV)/bin/activate && ruff format --check app tests scripts
	. $(VENV)/bin/activate && pytest
	. $(VENV)/bin/activate && python scripts/scan_project.py --input examples --output data/reports/examples-report.json --project-name examples
