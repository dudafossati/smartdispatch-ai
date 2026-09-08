import logging
import math

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.job import Job, JobStatus
from app.models.technician import Technician, TechnicianStatus

logger = logging.getLogger(__name__)


def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate the great-circle distance in km between two lat/long points."""
    R = 6371  # Earth's radius in km

    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    delta_lat = math.radians(lat2 - lat1)
    delta_lon = math.radians(lon2 - lon1)

    a = ((math.sin(delta_lat/2))**2) + math.cos(lat1_rad) * math.cos(lat2_rad) * (math.sin(delta_lon/2)**2)
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))

    return R * c


async def find_closest_available_technician(db: AsyncSession, job: Job) -> Technician | None:
    result = await db.execute(
        select(Technician).where(Technician.status == TechnicianStatus.AVAILABLE)
    )
    available_technicians = result.scalars().all()
    if not available_technicians:
        return None
    closest = min(
        available_technicians,
        key=lambda tech: haversine_distance(job.latitude, job.longitude, tech.latitude, tech.longitude),
    )
    return closest


async def auto_assign_job(db: AsyncSession, job: Job) -> Job | None:
    technician = await find_closest_available_technician(db, job)
    if technician is None:
        logger.warning(f"No available technician found for job {job.id}")
        return None

    job.technician_id = technician.id
    job.status = JobStatus.ASSIGNED
    technician.status = TechnicianStatus.BUSY

    await db.commit()
    await db.refresh(job)
    logger.info(f"Job {job.id} assigned to technician {technician.id} ({technician.name})")
    return job


async def start_job(db: AsyncSession, job: Job) -> Job:
    if job.status != JobStatus.ASSIGNED:
        raise ValueError("Job must be assigned before it can be started")

    job.status = JobStatus.IN_PROGRESS

    await db.commit()
    await db.refresh(job)
    return job


async def complete_job(db: AsyncSession, job: Job) -> Job:
    if job.status != JobStatus.IN_PROGRESS:
        raise ValueError("Job must be in progress before it can be completed")

    job.status = JobStatus.COMPLETED

    if job.technician_id is not None:
        technician = await db.get(Technician, job.technician_id)
        technician.status = TechnicianStatus.AVAILABLE

    await db.commit()
    await db.refresh(job)
    logger.info(f"Job {job.id} completed, technician {job.technician_id} now available")
    return job


async def cancel_job(db: AsyncSession, job: Job) -> Job:
    if job.status in (JobStatus.COMPLETED, JobStatus.CANCELLED):
        raise ValueError("Job is already completed or cancelled")

    job.status = JobStatus.CANCELLED

    if job.technician_id is not None:
        technician = await db.get(Technician, job.technician_id)
        if technician.status == TechnicianStatus.BUSY:
            technician.status = TechnicianStatus.AVAILABLE

    await db.commit()
    await db.refresh(job)
    logger.info(f"Job {job.id} cancelled")
    return job
