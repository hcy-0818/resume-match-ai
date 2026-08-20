"""Resume upload, parsing pipeline and query helpers."""

import logging

from sqlalchemy.orm import Session

from app.agent.parse_agent import run_parse
from app.models.database import get_session
from app.models.match import MatchRecord
from app.models.resume import Resume
from app.schemas.api import ResumeDetailOut
from app.schemas.resume import ResumeInfo
from app.services.file_parser import parse_file
from app.utils.mask import mask_email, mask_phone

logger = logging.getLogger(__name__)


def create_resume(db: Session, filename: str, file_type: str) -> Resume:
    resume = Resume(filename=filename, file_type=file_type, status="processing")
    db.add(resume)
    db.commit()
    return resume


def _has_content(info: ResumeInfo) -> bool:
    """A parse counts as successful only if meaningful fields were found."""
    return bool(
        info.skills
        or info.education
        or info.work_experience
        or info.projects
        or info.summary.strip()
    )


def process_resume(resume_id: int, file_data: bytes) -> None:
    """Background task: parse the file, run the parse agent, store the result.

    Never logs resume content — only ids and status transitions.
    """
    session = get_session()
    try:
        resume = session.get(Resume, resume_id)
        if resume is None:
            logger.error("resume %s not found, aborting parse", resume_id)
            return
        parsed = parse_file(resume.filename, file_data)
        info, source_text = run_parse(parsed)
        if not _has_content(info):
            raise ValueError(
                "未能从文件中提取到有效的简历信息，"
                "请检查文件内容是否清晰完整后重新上传"
            )
        resume.raw_text = source_text or None
        resume.parsed_data = info.model_dump()
        resume.status = "done"
        session.commit()
        logger.info("resume %s parsed successfully", resume_id)
    except Exception as exc:  # noqa: BLE001 - persist the failure on the record
        logger.exception("resume %s parse failed", resume_id)
        if session.get(Resume, resume_id) is not None:
            resume = session.get(Resume, resume_id)
            resume.status = "failed"
            resume.error_message = str(exc)[:500]
            session.commit()
    finally:
        session.close()


def delete_resume(db: Session, resume: Resume) -> None:
    db.query(MatchRecord).filter(MatchRecord.resume_id == resume.id).delete()
    db.delete(resume)
    db.commit()


def build_match_text(info: ResumeInfo) -> str:
    """Compact text built from structured data, used for embedding/LLM matching."""
    parts = [f"姓名：{info.name}"]
    if info.years_of_experience is not None:
        parts.append(f"工作年限：{info.years_of_experience} 年")
    if info.skills:
        parts.append("技能：" + "、".join(info.skills))
    for edu in info.education:
        parts.append(
            f"教育：{edu.school} {edu.degree} {edu.major}"
            + (f"（{edu.start_date} ~ {edu.end_date}）" if edu.start_date or edu.end_date else "")
        )
    for work in info.work_experience:
        period = f"{work.start_date} ~ {work.end_date or '至今'}"
        parts.append(f"工作：{work.company} {work.position}（{period}）{work.description}")
    for project in info.projects:
        parts.append(f"项目：{project.name}（{project.role}）技术栈：{'、'.join(project.tech_stack)}。{project.description}")
    if info.summary:
        parts.append(f"自我评价：{info.summary}")
    return "\n".join(parts)


def _masked_info(info: ResumeInfo) -> ResumeInfo:
    return info.model_copy(update={"phone": mask_phone(info.phone), "email": mask_email(info.email)})


def to_detail(resume: Resume) -> ResumeDetailOut:
    """Detail view with PII masked."""
    parsed = None
    if resume.parsed_data:
        parsed = _masked_info(ResumeInfo.model_validate(resume.parsed_data))
    return ResumeDetailOut(
        id=resume.id,
        filename=resume.filename,
        file_type=resume.file_type,
        status=resume.status,
        error_message=resume.error_message,
        match_status=resume.match_status,
        created_at=resume.created_at,
        parsed=parsed,
        raw_text=None,  # raw resume text is never exposed over the API
    )
