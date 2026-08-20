"""Match workflow: retrieval, ranking and persistence logic."""

from app.agent.match_agent import run_match
from app.models.job import Job
from app.schemas.match import MatchAnalysis


def _job(job_id: int, title: str) -> Job:
    return Job(
        id=job_id,
        title=title,
        company="示例公司",
        description=f"{title}岗位职责描述",
        requirements="熟悉 Python",
    )


def test_run_match_ranks_by_score(app):
    jobs = [_job(1, "Java 后端开发工程师"), _job(2, "Python 后端开发工程师")]
    results = run_match("Python 工程师简历", jobs, top_k=5)
    assert [job_id for job_id, _ in results] == [2, 1]
    assert results[0][1].score == 95
    assert isinstance(results[0][1], MatchAnalysis)


def test_run_match_empty_inputs(app):
    assert run_match("", [], top_k=5) == []
    assert run_match("   ", [_job(1, "X")], top_k=5) == []


def test_run_match_top_k_limits_jobs(app):
    jobs = [_job(i, f"岗位 {i}") for i in range(1, 6)]
    # 5 jobs > top_k 3 -> vector search path (fake embeddings) selects 3.
    results = run_match("Python 工程师简历", jobs, top_k=3)
    assert len(results) == 3
