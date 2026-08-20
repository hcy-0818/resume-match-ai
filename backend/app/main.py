"""FastAPI application entry point."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes_jobs import router as jobs_router
from app.api.routes_resumes import router as resumes_router
from app.core.config import get_settings
from app.core.logging import setup_logging
from app.models.database import create_tables, get_session, init_engine
from app.services.seed import seed_jobs_if_empty

setup_logging()


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_engine()
    create_tables()
    session = get_session()
    try:
        seed_jobs_if_empty(session)
    finally:
        session.close()
    yield


app = FastAPI(
    title="智能简历解析与岗位匹配系统",
    description="AI Agent: resume parsing (text & vision) and job matching",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=get_settings().cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(resumes_router)
app.include_router(jobs_router)


@app.get("/api/health", tags=["system"])
def health() -> dict:
    return {"status": "ok"}
