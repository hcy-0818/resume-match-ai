"""Central factory for LLM and embedding clients.

Rule (see CLAUDE.md): LLM instances may only be created here, never in
business code. Tests monkeypatch these factories to avoid real API calls.
"""

from functools import lru_cache

from langchain_openai import ChatOpenAI, OpenAIEmbeddings

from app.core.config import get_settings


def _api_key() -> str:
    # Placeholder keeps client construction valid when the key is not
    # configured yet; real calls will fail with 401 until .env is filled.
    return get_settings().dashscope_api_key or "-"


@lru_cache
def get_text_llm() -> ChatOpenAI:
    """Qwen text model for parsing and matching."""
    s = get_settings()
    return ChatOpenAI(
        model=s.qwen_text_model,
        base_url=s.dashscope_base_url,
        api_key=_api_key(),
        temperature=0.1,
        timeout=120,
    )


@lru_cache
def get_vision_llm() -> ChatOpenAI:
    """Qwen-VL model for image / scanned resume recognition."""
    s = get_settings()
    return ChatOpenAI(
        model=s.qwen_vision_model,
        base_url=s.dashscope_base_url,
        api_key=_api_key(),
        temperature=0.1,
        timeout=120,
    )


@lru_cache
def get_embeddings() -> OpenAIEmbeddings:
    """DashScope embedding model via the OpenAI-compatible endpoint."""
    s = get_settings()
    return OpenAIEmbeddings(
        model=s.embedding_model,
        base_url=s.dashscope_base_url,
        api_key=_api_key(),
    )
