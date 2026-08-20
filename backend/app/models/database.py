"""Engine/session management.

The engine is initialized lazily so tests can point it at a temporary
database before the first use.
"""

from collections.abc import Generator
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import get_settings


class Base(DeclarativeBase):
    pass


_engine = None
_SessionLocal = None


def init_engine(database_url: str | None = None) -> None:
    global _engine, _SessionLocal
    url = database_url or get_settings().resolved_database_url
    if url.startswith("sqlite:///"):
        db_path = Path(url[len("sqlite:///") :])
        db_path.parent.mkdir(parents=True, exist_ok=True)
    _engine = create_engine(url, connect_args={"check_same_thread": False})
    _SessionLocal = sessionmaker(bind=_engine, autoflush=False, expire_on_commit=False)


def create_tables() -> None:
    if _engine is None:
        init_engine()
    Base.metadata.create_all(_engine)


def get_session() -> Session:
    """Session factory for services and background tasks."""
    if _SessionLocal is None:
        init_engine()
    return _SessionLocal()


def get_db() -> Generator[Session, None, None]:
    """FastAPI dependency."""
    session = get_session()
    try:
        yield session
    finally:
        session.close()
