run:
	uv run python manage.py runserver

makemigrations:
	uv run python manage.py makemigrations

migrate:
	uv run python manage.py migrate

pre-commit:
	uv run ruff format && uv run ruff check --fix

requirements:
	uv export --format requirements.txt -o requirements.txt
