from pydantic import BaseModel, ConfigDict, Field

from app.models.technician import TechnicianStatus


class TechnicianCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    skills: list[str]
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)


class TechnicianRead(BaseModel):
    id: int
    name: str
    status: TechnicianStatus
    skills: list[str]
    latitude: float
    longitude: float

    model_config = ConfigDict(from_attributes=True)
