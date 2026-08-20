from datetime import datetime

from sqlalchemy import JSON, DateTime, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.models.database import Base


class Resume(Base):
    """A resume uploaded for parsing, plus its structured result."""

    __tablename__ = "resumes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    filename: Mapped[str] = mapped_column(String(255))
    file_type: Mapped[str] = mapped_column(String(16))  # pdf / docx / png / jpg
    # processing / done / failed
    status: Mapped[str] = mapped_column(String(16), default="processing")
    error_message: Mapped[str | None] = mapped_column(String(500), nullable=True)
    # Original text for text-based resumes (None for image-based ones).
    raw_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    # Structured ResumeInfo serialized as JSON.
    parsed_data: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    # Matching progress: idle / running / done / failed
    match_status: Mapped[str] = mapped_column(String(16), default="idle")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )
