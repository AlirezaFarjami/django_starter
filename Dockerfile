# syntax=docker/dockerfile:1
FROM python:3.14-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy

WORKDIR /app

# uv: fast, reproducible installs straight from uv.lock (pinned for reproducible builds)
COPY --from=ghcr.io/astral-sh/uv:0.9 /uv /uvx /bin/

# Build deps for psycopg2-binary are bundled in the wheel, so no apt needed.

# Install dependencies first for better layer caching.
COPY pyproject.toml uv.lock ./
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev --no-install-project

# Copy the application and install the project itself.
COPY . /app/
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev

ENV PATH="/app/.venv/bin:$PATH"

# Run as an unprivileged user; only staticfiles (collectstatic runs at
# container start, once env vars are available) and media (uploads,
# FILE_UPLOAD_TEMP_DIR) need to be writable.
RUN groupadd --system app \
    && useradd --system --gid app --home-dir /app app \
    && mkdir -p /app/staticfiles /app/media /app/logs \
    && chown app:app /app/staticfiles /app/media /app/logs
USER app

EXPOSE 8000

ENTRYPOINT ["./docker-entrypoint.sh"]
