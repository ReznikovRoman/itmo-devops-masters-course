.PHONY: install lint test sast check

install:
	pip install --break-system-packages -r requirements.txt

lint:
	ruff check app metrics tests

test:
	PYTHONPATH=. pytest tests -q

sast:
	bandit -r app metrics

check: lint test sast
