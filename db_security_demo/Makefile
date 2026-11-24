.PHONY: install lint test sast check

install:
	pip install --break-system-packages -r requirements.txt

lint:
	ruff check mongo_auth postgres_roles secrets_demo tests

test:
	pytest -q

sast:
	bandit -r mongo_auth postgres_roles secrets_demo

check: lint test sast
