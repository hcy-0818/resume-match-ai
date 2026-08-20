"""Resume endpoints: upload, list, detail, delete, match."""

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.database import get_db
from app.models.job import Job
from app.models.resume import Resume
from app.schemas.api import MessageOut, ResumeDetailOut, ResumeOut, RevealedContact
from app.schemas.match import MatchOut, MatchStartOut
from app.schemas.resume import ResumeInfo
from app.services import match_service, resume_service
from app.services.file_parser import ALLOWED_EXTENSIONS

router = APIRouter(prefix="/api/resumes", tags=["resumes"])


def _get_resume_or_404(db: Session, resume_id: int) -> Resume:
    resume = db.get(Resume, resume_id)
    if resume is None:
        raise HTTPException(status_code=404, detail="简历不存在")
    return resume


@router.post("/upload", response_model=ResumeOut, status_code=status.HTTP_201_CREATED)
async def upload_resume(
    file: UploadFile,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
) -> Resume:
    settings = get_settings()
    ext = "." + file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="仅支持 PDF / DOCX / PNG / JPG 格式")

    data = await file.read()
    if len(data) > settings.max_upload_mb * 1024 * 1024:
        raise HTTPException(status_code=413, detail=f"文件超过 {settings.max_upload_mb}MB 限制")
    if not data:
        raise HTTPException(status_code=400, detail="文件内容为空")

    resume = resume_service.create_resume(db, file.filename, ext.lstrip("."))
    background_tasks.add_task(resume_service.process_resume, resume.id, data)
    return resume


@router.get("", response_model=list[ResumeOut])
def list_resumes(db: Session = Depends(get_db)) -> list[Resume]:
    return db.query(Resume).order_by(Resume.created_at.desc()).all()


@router.get("/{resume_id}", response_model=ResumeDetailOut)
def get_resume(resume_id: int, db: Session = Depends(get_db)) -> ResumeDetailOut:
    return resume_service.to_detail(_get_resume_or_404(db, resume_id))


@router.get("/{resume_id}/reveal", response_model=RevealedContact)
def reveal_contact(resume_id: int, db: Session = Depends(get_db)) -> RevealedContact:
    """Explicitly fetch unmasked PII fields. Default detail view stays masked."""
    resume = _get_resume_or_404(db, resume_id)
    if not resume.parsed_data:
        raise HTTPException(status_code=400, detail="简历尚未解析完成")
    info = ResumeInfo.model_validate(resume.parsed_data)
    return RevealedContact(name=info.name, phone=info.phone, email=info.email)


@router.delete("/{resume_id}", response_model=MessageOut)
def delete_resume(resume_id: int, db: Session = Depends(get_db)) -> MessageOut:
    resume_service.delete_resume(db, _get_resume_or_404(db, resume_id))
    return MessageOut(message="删除成功")


@router.post("/{resume_id}/match", response_model=MatchStartOut)
def start_match(
    resume_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
) -> MatchStartOut:
    resume = _get_resume_or_404(db, resume_id)
    if resume.status != "done":
        raise HTTPException(status_code=400, detail="简历尚未解析完成")
    if not db.query(Job).count():
        raise HTTPException(status_code=400, detail="岗位库为空，请先添加岗位")
    match_service.start_match(db, resume)
    background_tasks.add_task(match_service.run_match_task, resume_id)
    return MatchStartOut(resume_id=resume_id, status="running")


@router.get("/{resume_id}/matches", response_model=list[MatchOut])
def list_matches(resume_id: int, db: Session = Depends(get_db)) -> list[MatchOut]:
    _get_resume_or_404(db, resume_id)
    records = match_service.list_matches(db, resume_id)
    jobs = {job.id: job for job in db.query(Job).all()}
    return [
        MatchOut(
            id=record.id,
            resume_id=record.resume_id,
            job_id=record.job_id,
            job_title=jobs[record.job_id].title if record.job_id in jobs else "已删除岗位",
            company=jobs[record.job_id].company if record.job_id in jobs else None,
            location=jobs[record.job_id].location if record.job_id in jobs else None,
            score=record.score,
            summary=record.summary,
            matched_requirements=record.matched_requirements,
            missing_requirements=record.missing_requirements,
            suggestions=record.suggestions,
            created_at=record.created_at,
        )
        for record in records
    ]
