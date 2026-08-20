"""Chroma wrapper for job posting embeddings."""

import logging
from functools import lru_cache

from langchain_chroma import Chroma

from app.core import llm
from app.core.config import get_settings

logger = logging.getLogger(__name__)

COLLECTION_NAME = "jobs"


class JobVectorStore:
    """Persistent Chroma store, one document per job keyed by job id."""

    def __init__(self, persist_directory: str):
        self._store = Chroma(
            collection_name=COLLECTION_NAME,
            persist_directory=persist_directory,
            embedding_function=llm.get_embeddings(),
        )

    def add(self, job_id: int, text: str) -> None:
        self._store.add_texts(
            texts=[text],
            metadatas=[{"job_id": job_id}],
            ids=[f"job-{job_id}"],
        )

    def update(self, job_id: int, text: str) -> None:
        self.delete(job_id)
        self.add(job_id, text)

    def delete(self, job_id: int) -> None:
        self._store.delete(ids=[f"job-{job_id}"])

    def search(self, query: str, k: int) -> list[int]:
        """Return up to k job ids most similar to the query."""
        docs = self._store.similarity_search_with_score(query, k=k)
        return [doc.metadata["job_id"] for doc, _ in docs]

    def count(self) -> int:
        try:
            return self._store._collection.count()  # noqa: SLF001
        except Exception:  # noqa: BLE001 - empty store on some versions
            logger.exception("failed to read collection count")
            return 0


@lru_cache
def get_job_vector_store() -> JobVectorStore:
    return JobVectorStore(persist_directory=get_settings().resolved_chroma_dir)
