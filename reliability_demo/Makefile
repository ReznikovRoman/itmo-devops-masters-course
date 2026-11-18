.PHONY: install lint test sast check build

install:
	pip install --break-system-packages -r requirements.txt

lint:
	ruff check app tests chaos

test:
	pytest -q

sast:
	bandit -r app

check: lint test sast

build:
	docker compose build
