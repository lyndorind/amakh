FROM python:3.15-slim-bookworm AS builder

COPY --from=ghcr.io/astral-sh/uv:0.13.1 /uv /usr/local/bin/uv
WORKDIR /app

COPY pyproject.toml uv.lock README.md ./
COPY src ./src

RUN uv sync --no-dev --no-editable

FROM python:3.15-slim-bookworm

WORKDIR /app
COPY --from=builder /app/.venv /app/.venv

ENV PATH="/app/.venv/bin:$PATH" \
    OTEL_SERVICE_NAME="my-rest-api" \
    OTEL_EXPORTER_OTLP_ENDPOINT="http://otel-collector:4317"

USER 10001:10001

EXPOSE 8000

CMD ["uvicorn", "my_rest_api.main:app", "--host", "0.0.0.0", "--port", "8000"]