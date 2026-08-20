"""Shared fixtures: isolated DB/vector store, fake LLM, API client."""

import pytest
from fastapi.testclient import TestClient
from langchain_core.embeddings import FakeEmbeddings

from tests.fakes import make_fake_llm


@pytest.fixture()
def app(tmp_path, monkeypatch):
    """FastAPI app wired to a temp database and fake LLM clients."""
    from app.core import config, llm
    from app.models import database
    from app.vectordb import store

    settings = config.get_settings()
    monkeypatch.setattr(settings, "database_url", f"sqlite:///{(tmp_path / 'test.db').as_posix()}")
    monkeypatch.setattr(settings, "chroma_dir", str(tmp_path / "chroma"))
    # Large enough to cover all 10 seed jobs -> deterministic full analysis.
    monkeypatch.setattr(settings, "match_top_k", 10)

    database.init_engine()
    database.create_tables()

    fake_llm = make_fake_llm()
    monkeypatch.setattr(llm, "get_text_llm", lambda: fake_llm)
    monkeypatch.setattr(llm, "get_vision_llm", lambda: fake_llm)
    monkeypatch.setattr(llm, "get_embeddings", lambda: FakeEmbeddings(size=32))
    store.get_job_vector_store.cache_clear()

    from app.main import app as fastapi_app

    return fastapi_app


@pytest.fixture()
def client(app):
    with TestClient(app) as test_client:
        yield test_client
