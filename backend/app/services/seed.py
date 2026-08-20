"""Seed the job pool with built-in sample postings on first startup."""

import json
import logging
from pathlib import Path

from sqlalchemy.orm import Session

from app.models.job import Job
from app.services.job_service import _vectorize_or_warn

logger = logging.getLogger(__name__)

SEED_FILE = Path(__file__).resolve().parents[1] / "seed" / "jobs.json"


def seed_jobs_if_empty(db: Session) -> int:
    """Insert sample jobs when the job table is empty. Returns count added."""
    if db.query(Job).count() > 0:
        return 0
    data = json.loads(SEED_FILE.read_text(encoding="utf-8"))
    count = 0
    for item in data:
        job = Job(**item)
        db.add(job)
        db.commit()
        _vectorize_or_warn(job)
        count += 1
    logger.info("seeded %s sample jobs", count)
    return count
