"""Application settings loaded from environment / .env via pydantic-settings."""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[2]  # backend/ (core -> app -> backend)


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # DashScope (阿里云百炼, OpenAI-compatible endpoint)
    dashscope_api_key: str = ""
    dashscope_base_url: str = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    qwen_text_model: str = "qwen-max"
    qwen_vision_model: str = "qwen-vl-max"
    embedding_model: str = "text-embedding-v4"

    # Storage
    database_url: str = "sqlite:///data/app.db"
    chroma_dir: str = "data/chroma"

    # Application behavior
    max_upload_mb: int = 10
    match_top_k: int = 10
    cors_origins: str = "http://localhost:5173"

    @property
    def resolved_database_url(self) -> str:
        """Resolve a relative sqlite path against the backend directory."""
        prefix = "sqlite:///"
        if self.database_url.startswith(prefix):
            db_path = self.database_url[len(prefix) :]
            if not Path(db_path).is_absolute():
                return prefix + (BACKEND_DIR / db_path).as_posix()
        return self.database_url

    @property
    def resolved_chroma_dir(self) -> str:
        path = Path(self.chroma_dir)
        if not path.is_absolute():
            path = BACKEND_DIR / path
        return str(path)

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
