"""Match orchestration: run the match agent and persist MatchRecords."""

import logging

from sqlalchemy.orm import Session

from app.agent.match_agent import run_match
from app.models.database import get_session
from app.models.job import Job
from app.models.match import MatchRecord
from app.models.resume import Resume
from app.schemas.resume import ResumeInfo
from app.services.resume_service import build_match_text

logger = logging.getLogger(__name__)


def run_match_task(resume_id: int) -> None:
    """Background task: match one resume against the job pool."""
    session = get_session()
    try:
        resume = session.get(Resume, resume_id)
        if resume is None:
            logger.error("resume %s not found, aborting match", resume_id)
            return
        if not resume.parsed_data:
            raise ValueError("简历尚未解析完成，无法匹配")

        text = build_match_text(ResumeInfo.model_validate(resume.parsed_data))
        if len(text.strip()) < 20:
            raise ValueError("简历解析结果内容过少，无法进行有效匹配")
        jobs = session.query(Job).all()
        results = run_match(text, jobs)

        session.query(MatchRecord).filter(MatchRecord.resume_id == resume_id).delete()
        for job_id, analysis in results:
            session.add(
                MatchRecord(
                    resume_id=resume_id,
                    job_id=job_id,
                    score=analysis.score,
                    summary=analysis.summary,
                    matched_requirements=analysis.matched_requirements,
                    missing_requirements=analysis.missing_requirements,
                    suggestions=analysis.suggestions,
                )
            )
        resume.match_status = "done"
        session.commit()
        logger.info("resume %s matched %s jobs", resume_id, len(results))
    except Exception as exc:  # noqa: BLE001 - persist the failure on the record
        logger.exception("resume %s match failed", resume_id)
        if session.get(Resume, resume_id) is not None:
            resume = session.get(Resume, resume_id)
            resume.match_status = "failed"
            resume.error_message = str(exc)[:500]
            session.commit()
    finally:
        session.close()


def start_match(db: Session, resume: Resume) -> None:
    """Mark matching as running; the actual work runs as a background task."""
    resume.match_status = "running"
    db.commit()


def list_matches(db: Session, resume_id: int) -> list[MatchRecord]:
    return (
        db.query(MatchRecord)
        .filter(MatchRecord.resume_id == resume_id)
        .order_by(MatchRecord.score.desc())
        .all()
    )
