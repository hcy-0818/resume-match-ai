"""Job posting endpoints: CRUD and batch import."""

from fastapi import APIRouter, Depends, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.models.database import get_db
from app.models.job import Job
from app.schemas.job import JobCreate, JobImportResult, JobOut, JobUpdate
from app.services import job_service

router = APIRouter(prefix="/api/jobs", tags=["jobs"])


def _get_job_or_404(db: Session, job_id: int) -> Job:
    job = db.get(Job, job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="岗位不存在")
    return job


@router.get("", response_model=list[JobOut])
def list_jobs(db: Session = Depends(get_db)) -> list[Job]:
    return db.query(Job).order_by(Job.created_at.desc()).all()


@router.get("/{job_id}", response_model=JobOut)
def get_job(job_id: int, db: Session = Depends(get_db)) -> Job:
    return _get_job_or_404(db, job_id)


@router.post("", response_model=JobOut, status_code=status.HTTP_201_CREATED)
def create_job(payload: JobCreate, db: Session = Depends(get_db)) -> Job:
    return job_service.create_job(db, payload)


@router.put("/{job_id}", response_model=JobOut)
def update_job(job_id: int, payload: JobUpdate, db: Session = Depends(get_db)) -> Job:
    return job_service.update_job(db, _get_job_or_404(db, job_id), payload)


@router.delete("/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_job(job_id: int, db: Session = Depends(get_db)) -> None:
    job_service.delete_job(db, _get_job_or_404(db, job_id))


@router.post("/import", response_model=JobImportResult)
async def import_jobs(
    file: UploadFile,
    db: Session = Depends(get_db),
) -> JobImportResult:
    ext = "." + file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
    if ext not in job_service.IMPORT_EXTENSIONS:
        raise HTTPException(status_code=400, detail="仅支持 JSON / CSV / XLSX 格式")
    data = await file.read()
    if not data:
        raise HTTPException(status_code=400, detail="文件内容为空")
    imported, failed, errors = job_service.import_jobs(db, file.filename, data)
    return JobImportResult(imported=imported, failed=failed, errors=errors)
