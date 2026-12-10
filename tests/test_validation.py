"""Invalid input (422) and error-response (404) tests.

FastAPI validates request bodies and path parameters against the Pydantic
schemas before our endpoint code runs, and returns 422 with a list of errors.
"""
import pytest
from httpx import AsyncClient

VALID_JOB = {
    "site_address": "1 Validation Way",
    "description": "Validation test job",
    "latitude": 10.0,
    "longitude": 10.0,
}


def error_fields(response) -> set[str]:
    """Return the field names FastAPI reported as invalid."""
    return {error["loc"][-1] for error in response.json()["detail"]}


async def test_create_job_missing_field_returns_422(client: AsyncClient):
    payload = {k: v for k, v in VALID_JOB.items() if k != "description"}

    response = await client.post("/api/v1/jobs", json=payload)

    assert response.status_code == 422
    assert "description" in error_fields(response)


async def test_create_job_wrong_type_returns_422(client: AsyncClient):
    payload = {**VALID_JOB, "latitude": "not-a-number"}

    response = await client.post("/api/v1/jobs", json=payload)

    assert response.status_code == 422
    assert "latitude" in error_fields(response)


@pytest.mark.parametrize(
    "field, value",
    [
        ("latitude", 91.0),
        ("latitude", -91.0),
        ("longitude", 181.0),
        ("longitude", -181.0),
        ("site_address", ""),
    ],
)
async def test_create_job_out_of_range_returns_422(client: AsyncClient, field: str, value):
    payload = {**VALID_JOB, field: value}

    response = await client.post("/api/v1/jobs", json=payload)

    assert response.status_code == 422
    assert field in error_fields(response)


async def test_create_technician_skills_must_be_list_returns_422(client: AsyncClient):
    payload = {"name": "Bad Skills Tech", "skills": "plumbing", "latitude": 0.0, "longitude": 0.0}

    response = await client.post("/api/v1/technicians", json=payload)

    assert response.status_code == 422
    assert "skills" in error_fields(response)


async def test_get_job_non_integer_id_returns_422(client: AsyncClient):
    response = await client.get("/api/v1/jobs/abc")

    assert response.status_code == 422
    assert "job_id" in error_fields(response)


@pytest.mark.parametrize("action", ["assign", "start", "complete", "cancel"])
async def test_job_action_on_missing_job_returns_404(client: AsyncClient, action: str):
    response = await client.post(f"/api/v1/jobs/999999/{action}")

    assert response.status_code == 404
    assert response.json() == {"detail": "Job not found"}
