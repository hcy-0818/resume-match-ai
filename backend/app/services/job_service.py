"""Job posting CRUD, vectorization and batch import."""

import csv
import io
import json
import logging

from openpyxl import load_workbook
from sqlalchemy.orm import Session

from app.models.job import Job
from app.schemas.job import JobCreate, JobUpdate
from app.vectordb.store import get_job_vector_store

logger = logging.getLogger(__name__)

IMPORT_EXTENSIONS = {".json", ".csv", ".xlsx"}
IMPORT_FIELDS = ["title", "company", "department", "location", "description", "requirements"]


def job_text(job: Job) -> str:
    """The text used for embedding and LLM matching."""
    parts = [f"岗位：{job.title}"]
    if job.company:
        parts.append(f"公司：{job.company}")
    if job.department:
        parts.append(f"部门：{job.department}")
    if job.location:
        parts.append(f"地点：{job.location}")
    parts.append(f"岗位职责：\n{job.description}")
    if job.requirements:
        parts.append(f"任职要求：\n{job.requirements}")
    return "\n".join(parts)


def _vectorize_or_warn(job: Job) -> None:
    try:
        get_job_vector_store().add(job.id, job_text(job))
    except Exception:  # noqa: BLE001 - job stays usable, matching degrades
        logger.warning("failed to vectorize job %s", job.id, exc_info=True)


def create_job(db: Session, payload: JobCreate) -> Job:
    job = Job(**payload.model_dump())
    db.add(job)
    db.commit()
    _vectorize_or_warn(job)
    return job


def update_job(db: Session, job: Job, payload: JobUpdate) -> Job:
    for key, value in payload.model_dump(exclude_none=True).items():
        setattr(job, key, value)
    db.commit()
    _vectorize_or_warn(job)
    return job


def delete_job(db: Session, job: Job) -> None:
    job_id = job.id
    db.delete(job)
    db.commit()
    try:
        get_job_vector_store().delete(job_id)
    except Exception:  # noqa: BLE001
        logger.warning("failed to delete job %s from vector store", job_id, exc_info=True)


def _rows_from_json(data: bytes) -> list[dict]:
    payload = json.loads(data.decode("utf-8-sig"))
    if isinstance(payload, dict):
        # Support {"jobs": [...]} wrapper as well as a single job.
        payload = payload.get("jobs", [payload])
    if not isinstance(payload, list):
        raise ValueError("JSON must be a list of job objects or a single object")
    return [row for row in payload if isinstance(row, dict)]


def _rows_from_csv(data: bytes) -> list[dict]:
    text = data.decode("utf-8-sig")
    return list(csv.DictReader(io.StringIO(text)))


def _rows_from_xlsx(data: bytes) -> list[dict]:
    workbook = load_workbook(io.BytesIO(data), read_only=True)
    sheet = workbook.active
    rows = sheet.iter_rows(values_only=True)
    header = next(rows, None)
    if not header:
        return []
    return [dict(zip(header, row, strict=False)) for row in rows]


def _import_payload(row: dict) -> JobCreate | None:
    """Normalize a row to JobCreate; None if the row is invalid."""
    title = str(row.get("title") or "").strip()
    description = str(row.get("description") or "").strip()
    if not title or not description:
        return None
    clean: dict[str, str | None] = {}
    for field in IMPORT_FIELDS:
        value = row.get(field)
        clean[field] = str(value).strip() if value not in (None, "") else None
    return JobCreate(**clean)


def import_jobs(db: Session, filename: str, data: bytes) -> tuple[int, int, list[str]]:
    """Batch import jobs from JSON/CSV/XLSX.

    Returns (imported, failed, error messages).
    """
    ext = filename.lower().rsplit(".", 1)[-1] if "." in filename else ""
    try:
        if ext == "json":
            rows = _rows_from_json(data)
        elif ext == "csv":
            rows = _rows_from_csv(data)
        elif ext == "xlsx":
            rows = _rows_from_xlsx(data)
        else:
            raise ValueError(f"unsupported import format: .{ext}")
    except Exception as exc:  # noqa: BLE001
        return 0, 0, [f"文件解析失败：{exc}"]

    imported, failed, errors = 0, 0, []
    for index, row in enumerate(rows, start=2):  # row 1 is the header
        payload = _import_payload(row)
        if payload is None:
            failed += 1
            errors.append(f"第 {index} 行缺少 title 或 description")
            continue
        try:
            job = Job(**payload.model_dump())
            db.add(job)
            db.commit()
            _vectorize_or_warn(job)
            imported += 1
        except Exception as exc:  # noqa: BLE001
            db.rollback()
            failed += 1
            errors.append(f"第 {index} 行导入失败：{exc}")
    return imported, failed, errors
