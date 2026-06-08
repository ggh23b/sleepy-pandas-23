export PYTHONPATH=.

.PHONY: setup dev test

setup:
	python3.12 -m venv .venv
	. .venv/bin/activate && pip install -r requirements.txt

dev:
	. .venv/bin/activate && uvicorn app.main:app --port 8000 --reload

test:
	. .venv/bin/activate && pytest -q tests
