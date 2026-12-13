PY ?= python

.PHONY: install lint format test eval baseline compare examples panel all

install:
	$(PY) -m pip install -e ".[dev]"

lint:
	$(PY) -m ruff check .
	$(PY) -m ruff format --check .

format:
	$(PY) -m ruff format .
	$(PY) -m ruff check --fix .

test:
	$(PY) -m pytest -q

# Runs every eval case and exits 1 if any score drops below eval/baseline.json
eval:
	$(PY) -m brandworld.evals.runner

baseline:
	$(PY) -m brandworld.evals.runner --update-baseline

compare:
	$(PY) -m brandworld.evals.compare

panel:
	$(PY) scripts/make_panel.py

examples:
	rm -rf examples
	BRANDWORLD_MODEL=stub $(PY) -m brandworld.cli run --trend "Slow cleaning routines filmed as calm rituals" --auto-approve --out examples --db :memory:
	BRANDWORLD_MODEL=stub $(PY) -m brandworld.cli run --trend "Revolutionary zero waste cleaning hacks!" --auto-approve --out examples --db :memory:
	BRANDWORLD_MODEL=stub $(PY) -m brandworld.cli content-engine --out examples

all: lint test eval
