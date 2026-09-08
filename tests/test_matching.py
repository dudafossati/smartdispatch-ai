from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.technician import Technician, TechnicianStatus


async def test_assign_job_success(client: AsyncClient, db_session: AsyncSession):
    # Neutralize any available technicians left over from other tests
    result = await db_session.execute(select(Technician).where(Technician.status == TechnicianStatus.AVAILABLE))
    for tech in result.scalars().all():
        tech.status = TechnicianStatus.OFF_DUTY
    await db_session.commit()

    tech_response = await client.post(
        "/api/v1/technicians",
        json={"name": "Test Tech", "skills": ["plumbing"], "latitude": 10.0, "longitude": 10.0},
    )
    technician_id = tech_response.json()["id"]

    job_response = await client.post(
        "/api/v1/jobs",
        json={"site_address": "10 Match St", "description": "Assign test job", "latitude": 10.0, "longitude": 10.0},
    )
    job_id = job_response.json()["id"]

    response = await client.post(f"/api/v1/jobs/{job_id}/assign")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "assigned"
    assert data["technician_id"] == technician_id


async def test_assign_job_no_technician_available(client: AsyncClient, db_session: AsyncSession):
    # Ensure no technician is available, regardless of what earlier tests created
    result = await db_session.execute(select(Technician).where(Technician.status == TechnicianStatus.AVAILABLE))
    for tech in result.scalars().all():
        tech.status = TechnicianStatus.OFF_DUTY
    await db_session.commit()

    job_response = await client.post(
        "/api/v1/jobs",
        json={"site_address": "No Tech Rd", "description": "No technician job", "latitude": 0.0, "longitude": 0.0},
    )
    job_id = job_response.json()["id"]

    response = await client.post(f"/api/v1/jobs/{job_id}/assign")
    assert response.status_code == 409
    assert response.json()["detail"] == "No available technician found"
