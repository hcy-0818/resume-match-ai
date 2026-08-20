"""Match result schema — the target of LLM structured output."""

from datetime import datetime

from pydantic import BaseModel, Field


class MatchAnalysis(BaseModel):
    """One job-vs-resume analysis produced by the LLM."""

    score: int = Field(description="匹配度打分，0-100 整数")
    summary: str = Field(description="匹配度总结，2-3 句话")
    matched_requirements: list[str] = Field(
        default_factory=list, description="满足的岗位要求"
    )
    missing_requirements: list[str] = Field(
        default_factory=list, description="未满足的岗位要求"
    )
    suggestions: list[str] = Field(default_factory=list, description="针对性提升建议")


class MatchOut(BaseModel):
    id: int
    resume_id: int
    job_id: int
    job_title: str
    company: str | None
    location: str | None
    score: float
    summary: str
    matched_requirements: list[str]
    missing_requirements: list[str]
    suggestions: list[str]
    created_at: datetime


class MatchStartOut(BaseModel):
    resume_id: int
    status: str
