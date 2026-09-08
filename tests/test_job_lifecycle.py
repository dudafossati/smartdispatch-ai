from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.technician import Technician, TechnicianStatus


async def test_start_job_success(client: AsyncClient):
    await client.post(
        "/api/v1/technicians",
        json={"name": "Start Test Tech", "skills": ["plumbing"], "latitude": 20.0, "longitude": 20.0},
    )
    job_response = await client.post(
        "/api/v1/jobs",
        json={"site_address": "Start Test Rd", "description": "Start test job", "latitude": 20.0, "longitude": 20.0},
    )
    job_id = job_response.json()["id"]

    await client.post(f"/api/v1/jobs/{job_id}/assign")

    response = await client.post(f"/api/v1/jobs/{job_id}/start")
    assert response.status_code == 200
    assert response.json()["status"] == "in_progress"


async def test_start_job_invalid_transition(client: AsyncClient):
    job_response = await client.post(
        "/api/v1/jobs",
        json={"site_address": "Never Assigned Rd", "description": "Pending job", "latitude": 30.0, "longitude": 30.0},
    )
    job_id = job_response.json()["id"]

    response = await client.post(f"/api/v1/jobs/{job_id}/start")
    assert response.status_code == 409


async def test_cancel_job_frees_technician(client: AsyncClient, db_session: AsyncSession):
    tech_response = await client.post(
        "/api/v1/technicians",
        json={"name": "Cancel Test Tech", "skills": ["plumbing"], "latitude": 40.0, "longitude": 40.0},
    )
    technician_id = tech_response.json()["id"]

    job_response = await client.post(
        "/api/v1/jobs",
        json={"site_address": "Cancel Test Rd", "description": "Cancel test job", "latitude": 40.0, "longitude": 40.0},
    )
    job_id = job_response.json()["id"]

    assign_response = await client.post(f"/api/v1/jobs/{job_id}/assign")
    assert assign_response.json()["technician_id"] == technician_id

    cancel_response = await client.post(f"/api/v1/jobs/{job_id}/cancel")
    assert cancel_response.status_code == 200
    assert cancel_response.json()["status"] == "cancelled"

    result = await db_session.execute(select(Technician).where(Technician.id == technician_id))
    technician = result.scalar_one()
    assert technician.status == TechnicianStatus.AVAILABLE


async def test_cancel_job_already_terminal(client: AsyncClient):
    await client.post(
        "/api/v1/technicians",
        json={"name": "Terminal Test Tech", "skills": ["plumbing"], "latitude": 50.0, "longitude": 50.0},
    )
    job_response = await client.post(
        "/api/v1/jobs",
        json={"site_address": "Terminal Test Rd", "description": "Terminal test job", "latitude": 50.0, "longitude": 50.0},
    )
    job_id = job_response.json()["id"]

    await client.post(f"/api/v1/jobs/{job_id}/assign")
    await client.post(f"/api/v1/jobs/{job_id}/start")
    await client.post(f"/api/v1/jobs/{job_id}/complete")

    response = await client.post(f"/api/v1/jobs/{job_id}/cancel")
    assert response.status_code == 409
