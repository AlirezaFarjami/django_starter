.PHONY: run dev makemigrations migrate pre-commit requirements

run:
	uv run python manage.py runserver

dev:
	uv run --locked python manage.py migrate --noinput --settings=config.settings.dev
	@echo "Swagger UI  http://127.0.0.1:8000/api/docs/"
	@echo "Health      http://127.0.0.1:8000/api/v1/health/"
	uv run --locked python manage.py runserver --settings=config.settings.dev

makemigrations:
	uv run python manage.py makemigrations

migrate:
	uv run python manage.py migrate

pre-commit:
	uv run ruff format && uv run ruff check --fix

requirements:
	uv export --format requirements.txt -o requirements.txt
