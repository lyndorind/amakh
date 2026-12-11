# My REST API (`amakh`)

A FastAPI REST service built with Python, PostgreSQL, Docker, automated testing, observability stack, and GitHub Actions CI/CD pipelines.

## Tech Stack

- **Backend:** Python 3.15, FastAPI, Uvicorn, Pydantic
- **Database:** PostgreSQL 17 (`pg8000`)
- **Package & Environment Manager:** `uv`
- **Testing & Quality:** `pytest`, `pytest-cov`, `httpx`, `allure-pytest`, `ruff`, Postman, Apache JMeter
- **Observability & Alerting:** OpenTelemetry (SDK + OTel Collector Contrib), Prometheus, Loki, Tempo, Grafana, Grafana Cloud, Grafana Alloy, Slack
- **CI/CD & Security:** GitHub Actions, Docker, Docker Hub (`lyndorind/amakh`), Notation signing, SonarQube Cloud, Codecov, Snyk, Dependabot

## Project Structure

- `src/my_rest_api/` — FastAPI app (`main.py`), `/notes` router & PostgreSQL queries (`notes.py`), OpenTelemetry setup (`telemetry.py`)
- `tests/` — unit and integration tests (`test_main.py`, `test_notes.py`)
- `lab7/` — PostgreSQL schema (`schema.sql`) and JMeter load test plan (`notes-load.jmx`)
- `lab8/` — observability configs (`otel-collector`, `prometheus`, `loki`, `tempo`, `grafana`)
- `postman/` — Postman collection (`amakh-notes`)
- `compose.yaml` — API + PostgreSQL stack
- `compose.telemetry.yaml` — local observability stack (OTel Collector, Prometheus, Loki, Tempo, Grafana)

## Endpoints

- `GET /` — health/welcome message (`{"message": "Welcome to the REST API"}`)
- `GET /items` — returns a sample list of items
- `POST /notes` — creates a note in PostgreSQL (`{"text": "..."}`, 1–500 chars) and returns `201 Created`
- `GET /notes/{note_id}` — fetches a note by ID from PostgreSQL (or `404 Not Found`)
- `GET /docs` — interactive Swagger UI documentation

## Local Setup

Install dependencies:

```bash
uv sync
```

Run the API locally:

```bash
uv run uvicorn src.my_rest_api.main:app --reload
```

The service will be available at `http://localhost:8000` (Swagger UI at `http://localhost:8000/docs`).

## Running with Docker & Observability Stack

1. Ensure the database password secret file exists at `.secrets/db_password`.
2. Start the API and PostgreSQL:

```bash
docker compose up -d --build
```

3. Start the full stack with telemetry (OTel Collector, Prometheus, Loki, Tempo, Grafana):

```bash
docker compose -f compose.yaml -f compose.telemetry.yaml up -d
```

- **API:** `http://127.0.0.1:8001`
- **Grafana:** `http://127.0.0.1:3000`

## Testing & Linting

Run tests with `pytest` (using the virtual environment):

```bash
.\.venv\Scripts\python.exe -m pytest
```

Run the linter:

```bash
.\.venv\Scripts\ruff.exe check .
```

- **Load testing:** `lab7/notes-load.jmx` (Apache JMeter 5.6.3)
- **API collection:** `postman/collections/amakh-notes`

## Telemetry & Monitoring

The application is instrumented with OpenTelemetry (`src/my_rest_api/telemetry.py`) and exports traces, metrics, and logs via OTLP gRPC to the OpenTelemetry Collector (`otel-collector:4317`):

- **Traces** → Tempo
- **Logs** → Loki (custom `OTelLoggingHandler`)
- **Metrics** → Prometheus (`:8889`) → Grafana & Grafana Cloud (via Grafana Alloy with Fleet Management `remotecfg`)
- **Alerting** → Grafana Cloud alert rules connected to Slack notifications

## CI/CD Pipelines

GitHub Actions workflows in `.github/workflows/`:

- `pr.yml` — `ruff check .`, `pytest` (minimum 90% coverage), Codecov upload, and Allure report generation
- `pr-builder.yml` — SonarQube Cloud analysis
- `pr-container.yml` — PR Docker image build verification
- `pr-jmeter.yml` — automated JMeter load tests against API + PostgreSQL
- `release.yml` & `docker-release.yml` — automated GitHub Releases (from `CHANGELOG.md`), Docker Hub publishing, Notation image signing, and Slack release notifications
- `container-scan.yml` — scheduled Snyk container vulnerability scan