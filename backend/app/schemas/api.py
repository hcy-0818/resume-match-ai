"""API request/response schemas."""

from datetime import datetime

from pydantic import BaseModel

from app.schemas.resume import ResumeInfo


class ResumeOut(BaseModel):
    id: int
    filename: str
    file_type: str
    status: str
    error_message: str | None
    match_status: str
    created_at: datetime


class ResumeDetailOut(ResumeOut):
    """Detail view; PII fields are masked for safe display."""

    parsed: ResumeInfo | None = None
    raw_text: str | None = None


class MessageOut(BaseModel):
    message: str


class RevealedContact(BaseModel):
    """Full PII values, returned only by the explicit reveal endpoint."""

    name: str
    phone: str
    email: str
