# SmartDispatch AI

[![tests](https://github.com/dudafossati/smartdispatch-ai/actions/workflows/tests.yml/badge.svg)](https://github.com/dudafossati/smartdispatch-ai/actions/workflows/tests.yml)

A dispatch backend for field-service jobs. It stores jobs and technicians,
assigns each new job to the closest available technician, and moves the job
through its lifecycle (`pending → assigned → in_progress → completed`, or `cancelled`).

**Stack:** Python 3.12 · FastAPI · Pydantic · SQLAlchemy 2 (async) · PostgreSQL · Alembic · Docker · pytest · GitHub Actions

## API

| Method | Path | What it does |
| --- | --- | --- |
| `POST` | `/api/v1/technicians` | Create a technician |
| `GET` | `/api/v1/technicians` | List technicians |
| `POST` | `/api/v1/jobs` | Create a job |
| `GET` | `/api/v1/jobs` | List jobs |
| `GET` | `/api/v1/jobs/{id}` | Get one job (404 if missing) |
| `POST` | `/api/v1/jobs/{id}/assign` | Assign the closest available technician (409 if none) |
| `POST` | `/api/v1/jobs/{id}/start` · `/complete` · `/cancel` | Lifecycle transitions (409 on an invalid transition) |
| `GET` | `/health`, `/api/v1/db-check` | Health and database checks |

Interactive docs are at `http://localhost:8000/docs` once the app is running.

## Run it

```bash
cp .env.example .env          # fill in POSTGRES_USER, POSTGRES_PASSWORD, POSTGRES_DB
docker compose up --build -d

# Create the tables (run from your machine; the app image does not include alembic/)
pip install -r requirements.txt
export DATABASE_URL=postgresql+asyncpg://<user>:<password>@localhost:5432/<db>
alembic upgrade head
```

## Tests

The suite runs against a real PostgreSQL database and calls the API in-process
through `httpx.ASGITransport`, so no server needs to be running.

| File | Covers |
| --- | --- |
| `tests/test_jobs.py` | Creating, listing and fetching jobs; 404 for a missing job |
| `tests/test_matching.py` | Closest-technician assignment; 409 when nobody is available |
| `tests/test_job_lifecycle.py` | Valid transitions and 409 for invalid ones |
| `tests/test_validation.py` | 422 for missing fields, wrong types, out-of-range coordinates and bad path params; 404 for actions on a missing job |
| `tests/test_haversine.py` | Unit tests for the distance function |

Run them locally with the docker-compose database up and an empty `smartdispatch_test` database created in it:

```bash
pip install -r requirements-dev.txt
export DATABASE_URL=postgresql+asyncpg://<user>:<password>@localhost:5432/smartdispatch_test
export TEST_DATABASE_URL=$DATABASE_URL
pytest -v
```

The same suite runs on every push and pull request in GitHub Actions
(`.github/workflows/tests.yml`), against a throwaway Postgres container.
