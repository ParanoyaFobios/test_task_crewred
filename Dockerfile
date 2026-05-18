FROM python:3.12-slim

# Pin uv version for reproducible builds (see https://docs.astral.sh/uv/guides/integration/docker/)
COPY --from=ghcr.io/astral-sh/uv:0.11.14 /uv /uvx /bin/

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DATABASE_PATH=/app/data/db.sqlite3 \
    UV_NO_DEV=1

RUN mkdir -p /app/data

# Install dependencies first (better layer caching; matches local uv.lock)
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-install-project

COPY . .

RUN sed -i 's/\r$//' entrypoint.sh && chmod +x entrypoint.sh

# Use the project virtual environment created by uv sync
ENV PATH="/app/.venv/bin:$PATH"

EXPOSE 8000

ENTRYPOINT ["./entrypoint.sh"]
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
