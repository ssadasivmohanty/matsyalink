# MatsyaLink Backend — Developer Commands

.PHONY: install dev test lint format migrate seed shell

install:
	pip install -r requirements-dev.txt --break-system-packages

dev:
	FLASK_ENV=development python run.py

test:
	FLASK_ENV=testing pytest tests/ -v --cov=app --cov-report=term-missing

lint:
	flake8 app/ tests/
	isort --check-only app/ tests/

format:
	black app/ tests/
	isort app/ tests/

migrate-init:
	flask db init

migrate:
	flask db migrate -m "$(msg)"

upgrade:
	flask db upgrade

downgrade:
	flask db downgrade

seed:
	python scripts/seed_data.py

shell:
	flask shell

worker:
	celery -A app.tasks.celery_app.celery worker --loglevel=info

beat:
	celery -A app.tasks.celery_app.celery beat --loglevel=info

clean:
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name ".pytest_cache" -delete
