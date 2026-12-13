PY ?= python

.PHONY: install lint format test eval baseline compare examples panel all eval-live judge-live examples-live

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
	$(PY) -m brandworld.evals.runner --agents stub

baseline:
	$(PY) -m brandworld.evals.runner --agents stub --update-baseline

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

# ---- Live model targets (need ANTHROPIC_API_KEY in .env; cost money; not run in CI) ----
# Sonnet 5.5 agents + Haiku 5.5 judge on all cases. Reported, not gated by the offline baseline.
eval-live:
	$(PY) -m brandworld.evals.runner --judge --workers 6 --results eval/results-live

# Haiku 5.5 judge on the offline outputs, which are the outputs the review sheet covers.
judge-live:
	$(PY) -m brandworld.evals.runner --agents stub --judge --workers 6 --results eval/results-judge-live
	$(PY) -m brandworld.evals.compare --judge eval/results-judge-live/judge_scores.csv

examples-live:
	rm -rf examples-live
	$(PY) -m brandworld.cli run --trend "Slow cleaning routines filmed as calm rituals" --auto-approve --out examples-live --db :memory:
	$(PY) -m brandworld.cli run --trend "Revolutionary zero waste cleaning hacks!" --auto-approve --out examples-live --db :memory:
	$(PY) -m brandworld.cli content-engine --out examples-live
