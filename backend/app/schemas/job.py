from datetime import datetime

from pydantic import BaseModel, Field


class JobCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    company: str | None = None
    department: str | None = None
    location: str | None = None
    description: str = Field(min_length=1)
    requirements: str | None = None


class JobUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    company: str | None = None
    department: str | None = None
    location: str | None = None
    description: str | None = None
    requirements: str | None = None


class JobOut(BaseModel):
    id: int
    title: str
    company: str | None
    department: str | None
    location: str | None
    description: str
    requirements: str | None
    created_at: datetime

    model_config = {"from_attributes": True}


class JobImportResult(BaseModel):
    imported: int
    failed: int
    errors: list[str] = Field(default_factory=list)
