from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.job import JobStatus


class JobCreate(BaseModel):
    site_address: str = Field(min_length=1, max_length=255)
    description: str = Field(min_length=1, max_length=1000)
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)


class JobRead(BaseModel):
    id: int
    status: JobStatus
    site_address: str
    description: str
    latitude: float
    longitude: float
    technician_id: int | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
